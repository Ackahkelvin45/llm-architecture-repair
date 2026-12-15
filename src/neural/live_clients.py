"""Live LLM clients: OpenRouter (Anthropic models) and OpenAI-compatible
direct APIs (OpenAI, DeepSeek).

Both clients implement the same LLMClient protocol as MockClient, so the
entire pipeline (BatchRunner, guardrails, generation, robustness) runs
unchanged against live keys. Every response's returned model string is
logged verbatim, alongside the provider's own call identifier and reported
cost, so each call can be reconciled against the provider's records
(section 3.4).

Model capabilities are NOT uniform, and sending a parameter a model
rejects fails the whole call. Verified against the live endpoints
2026-09-13:

- anthropic/claude-sonnet-5   accepts no temperature (provider default)
- anthropic/claude-haiku-4.5  accepts temperature
- deepseek-flash              accepts temperature, but it has NO EFFECT in
                              thinking mode, which is ON by default; the
                              thinking setting is therefore sent explicitly
- gpt-5.6-luna                accepts no temperature AND requires
                              max_completion_tokens, not max_tokens

Keys are read from environment variables at construction time, never
hard-coded:
- OPENROUTER_API_KEY  -> OpenRouterClient (Sonnet 5, Haiku 4.5)
- DEEPSEEK_API_KEY    -> OpenAICompatClient (deepseek-flash)
- OPENAI_API_KEY      -> OpenAICompatClient (gpt-5.6-luna)
"""

from __future__ import annotations

import json
import os
import pathlib
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from neural.llm_client import LLMClient, LLMResponse


def load_dotenv(path: str | os.PathLike = ".env") -> None:
    """Load KEY=VALUE lines from a .env file into os.environ.

    Real environment variables always win, so an exported key overrides the
    file. Called on import; a missing file is not an error. No dependency:
    keys must never be committed, so the file is gitignored and this loader
    stays deliberately small.
    """
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8")
    except OSError:
        return
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = value


load_dotenv()


# ---------------------------------------------------------------------------
# Model routing and capability table.
#
# Rates are USD per million tokens, used ONLY for the pre-call budget
# estimate and for providers that do not report cost themselves. OpenRouter
# reports an exact per-call cost, which the guard prefers over these
# figures. DeepSeek rates are the PEAK cache-miss figures, the conservative
# end of its time-of-day pricing.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModelSpec:
    """One pinned model plus the request dialect it accepts."""

    model_id: str
    role: str  # generator_a | generator_b | judge | robustness
    supports_temperature: bool
    token_param: str = "max_tokens"  # or "max_completion_tokens"
    rate_in: float = 5.0  # USD per million input tokens
    rate_out: float = 20.0  # USD per million output tokens
    # Extra body fields sent verbatim on every call (reasoning controls).
    extra_body: dict = field(default_factory=dict)

    def estimated_cost_usd(self, input_tokens: int, output_tokens: int) -> float:
        return (input_tokens * self.rate_in + output_tokens * self.rate_out) / 1_000_000


# OpenRouter namespaced slugs; ":batch" variants of the two Anthropic models
# exist at half these rates via OpenRouter's batch endpoint (24h window).
SONNET = ModelSpec(
    model_id="anthropic/claude-sonnet-5",
    role="generator_a",
    supports_temperature=False,  # verified: not in supported_parameters
    rate_in=2.0,
    rate_out=10.0,
)
HAIKU = ModelSpec(
    model_id="anthropic/claude-haiku-4.5",
    role="judge",
    supports_temperature=True,
    rate_in=1.0,
    rate_out=5.0,
)
# Provider-native IDs for the direct keys. "deepseek-v4-flash" is a retired
# alias that still routes here; the current name is pinned instead.
DEEPSEEK = ModelSpec(
    model_id="deepseek-flash",
    role="generator_b",
    supports_temperature=True,
    rate_in=0.3,
    rate_out=1.2,
    # Thinking is ON by default and its reasoning tokens are drawn from the
    # same budget as the answer, which truncates multi-file code output.
    # Disabled explicitly so the generation budget buys code, and so the
    # section 3.4 sampling disclosure describes what actually ran.
    extra_body={"thinking": {"type": "disabled"}},
)
LUNA = ModelSpec(
    model_id="gpt-5.6-luna",
    role="robustness",
    supports_temperature=False,  # verified: 400 on the parameter's presence
    token_param="max_completion_tokens",  # verified: 400 on max_tokens
    rate_in=0.2,
    rate_out=1.2,
    # A reasoning model spends output budget on reasoning before answering;
    # low effort keeps a one-word verdict inside the judge's token cap.
    extra_body={"reasoning_effort": "low"},
)

MODEL_SPECS = {s.role: s for s in (SONNET, HAIKU, DEEPSEEK, LUNA)}
RATES_PER_MTOKEN = {s.model_id: (s.rate_in, s.rate_out) for s in MODEL_SPECS.values()}


# ---------------------------------------------------------------------------
# Budget guard
# ---------------------------------------------------------------------------


class BudgetExceeded(RuntimeError):
    """Raised when the next call would push estimated spend past the ceiling."""


class BudgetSoftLimit(RuntimeError):
    """Raised when the run should stop scheduling NEW samples.

    Distinct from BudgetExceeded: the orchestrator catches this between
    samples and shuts down cleanly, so a run never stops between the votes
    of one sample and leaves a half-judged record.
    """


class CostGuard:
    """Tracks spend against a ceiling and refuses calls that would cross it.

    Two thresholds. The SOFT limit (a fraction of the ceiling) signals the
    orchestrator to stop starting new samples and finish the one in hand.
    The HARD ceiling refuses the individual call. Checks happen BEFORE the
    request is sent, using an upper-bound estimate, so the ceiling is never
    crossed by a call that has already been paid for; actual cost is then
    charged after the response arrives, preferring the provider's own
    reported figure over the rate table.

    Single-threaded by construction: nothing in the pipeline runs calls
    concurrently, so no locking is needed. Add one before parallelising.
    """

    def __init__(self, ceiling_usd: float, soft_fraction: float = 0.9) -> None:
        self.ceiling_usd = ceiling_usd
        self.soft_limit_usd = ceiling_usd * soft_fraction
        self.spent_usd = 0.0
        self.calls = 0
        self.estimated_only_calls = 0  # calls costed from rates, not reported

    # -- pre-call -----------------------------------------------------------

    def check_before_call(self, spec: ModelSpec, prompt_chars: int, max_tokens: int) -> float:
        """Refuse the call if its upper-bound cost would cross the ceiling.

        The estimate assumes the worst case: the full output budget is
        spent, and input is approximated at 4 characters per token.
        """
        estimated = spec.estimated_cost_usd(prompt_chars // 4, max_tokens)
        if self.spent_usd + estimated > self.ceiling_usd:
            raise BudgetExceeded(
                f"spend ${self.spent_usd:.4f} + worst-case ${estimated:.4f} for this call "
                f"exceeds ceiling ${self.ceiling_usd:.2f}; halted BEFORE sending the request"
            )
        return estimated

    def check_soft_limit(self) -> None:
        """Call between samples. Raises once the soft limit is reached."""
        if self.spent_usd >= self.soft_limit_usd:
            raise BudgetSoftLimit(
                f"spend ${self.spent_usd:.4f} reached the soft limit "
                f"${self.soft_limit_usd:.2f} of ceiling ${self.ceiling_usd:.2f}; "
                f"stopping cleanly between samples"
            )

    # -- post-call ----------------------------------------------------------

    def charge(
        self,
        spec_or_model: ModelSpec | str,
        token_usage: dict,
        reported_cost_usd: float | None = None,
    ) -> float:
        """Record the cost of a COMPLETED call.

        Prefers the provider's reported cost; falls back to the rate table
        and counts how often that fallback was used, so the run report can
        say what share of the total is estimated rather than reported.
        """
        if reported_cost_usd is not None:
            cost = float(reported_cost_usd)
        else:
            if isinstance(spec_or_model, ModelSpec):
                rate_in, rate_out = spec_or_model.rate_in, spec_or_model.rate_out
            else:
                rate_in, rate_out = RATES_PER_MTOKEN.get(spec_or_model, (5.0, 20.0))
            cost = (
                token_usage.get("input", 0) * rate_in
                + token_usage.get("output", 0) * rate_out
            ) / 1_000_000
            self.estimated_only_calls += 1
        self.spent_usd += cost
        self.calls += 1
        return cost

    def report(self) -> dict:
        return {
            "calls": self.calls,
            "spent_usd": round(self.spent_usd, 4),
            "ceiling_usd": self.ceiling_usd,
            "soft_limit_usd": round(self.soft_limit_usd, 4),
            "calls_costed_from_rate_table": self.estimated_only_calls,
        }


# ---------------------------------------------------------------------------
# HTTP with retries
# ---------------------------------------------------------------------------


class ProviderError(RuntimeError):
    """A provider returned an error that is not worth retrying."""


RETRYABLE_STATUS = {408, 409, 429, 500, 502, 503, 504}
MAX_ATTEMPTS = 8  # a per-minute rate limit needs more than a few short waits
BACKOFF_BASE_SECONDS = 2.0
MAX_BACKOFF_SECONDS = 90.0


def _post_json(url: str, headers: dict, payload: dict, timeout: int = 180) -> dict:
    """POST JSON once. Raises urllib HTTPError/URLError; no retries here."""
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def post_with_retries(
    url: str,
    headers: dict,
    payload: dict,
    timeout: int = 180,
    max_attempts: int = MAX_ATTEMPTS,
    sleep=time.sleep,
) -> dict:
    """POST with backoff on transient failures.

    Retries 429 and 5xx (honouring Retry-After when the provider sends it)
    and connection/timeout errors. Never retries 400/401/402/403/404: a
    malformed request, a bad key or an exhausted balance will fail
    identically every time, and retrying an out-of-credit error just delays
    the diagnosis. Nothing is charged to the budget until a call succeeds,
    so retrying cannot overspend.
    """
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return _post_json(url, headers, payload, timeout=timeout)
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", "replace")[:500]
            except Exception:  # pragma: no cover - body already consumed
                pass
            if exc.code not in RETRYABLE_STATUS or attempt == max_attempts:
                raise ProviderError(f"HTTP {exc.code} from {url}: {body}") from exc
            delay = _backoff_delay(attempt, exc.headers)
            last_error = exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt == max_attempts:
                raise ProviderError(f"connection failure to {url}: {exc}") from exc
            delay = _backoff_delay(attempt, None)
            last_error = exc
        sleep(delay)
    raise ProviderError(f"exhausted {max_attempts} attempts to {url}: {last_error}")


def _backoff_delay(attempt: int, headers=None) -> float:
    """How long to wait before the next attempt.

    Providers signal the wait in two different ways. ``Retry-After`` gives
    seconds directly. OpenRouter instead returns ``X-RateLimit-Reset`` as
    an epoch timestamp in milliseconds, and a per-minute window needs a
    wait measured against that clock: exponential backoff from a small base
    gives up long before the window rolls over.
    """
    if headers:
        retry_after = headers.get("Retry-After")
        if retry_after:
            try:
                return min(max(float(retry_after), 0.0), MAX_BACKOFF_SECONDS)
            except (TypeError, ValueError):
                pass
        reset = headers.get("X-RateLimit-Reset")
        if reset:
            try:
                seconds_until = float(reset) / 1000.0 - time.time()
                if 0 < seconds_until <= MAX_BACKOFF_SECONDS:
                    return seconds_until + 1.0  # clear the boundary
            except (TypeError, ValueError):
                pass
    jitter = random.uniform(0, 1)
    return min(BACKOFF_BASE_SECONDS * (2 ** (attempt - 1)) + jitter, MAX_BACKOFF_SECONDS)


class RateLimiter:
    """Client-side throttle: at most one call every ``min_interval`` seconds.

    Waiting for a 429 and retrying wastes wall-clock on a long unattended
    run and risks exhausting the retry budget on a per-minute window. Pacing
    the calls beneath the published limit avoids the error instead. The
    benchmark is single-threaded, so a timestamp is sufficient.
    """

    def __init__(self, min_interval_seconds: float = 0.0, sleep=time.sleep) -> None:
        self.min_interval = min_interval_seconds
        self._last_call = 0.0
        self._sleep = sleep

    def wait(self) -> float:
        if self.min_interval <= 0:
            return 0.0
        elapsed = time.monotonic() - self._last_call
        delay = self.min_interval - elapsed
        if delay > 0:
            self._sleep(delay)
        else:
            delay = 0.0
        self._last_call = time.monotonic()
        return delay


# OpenRouter caps new accounts at 20 requests per minute per Anthropic
# model (observed 2026-09-13). Three seconds between calls sits just under
# that; a mature account can lower it with --request-interval.
OPENROUTER_MIN_INTERVAL_SECONDS = 3.1


def _extract_message(data: dict, url: str) -> tuple[str, str | None]:
    """Pull content and finish_reason out of a chat-completions body.

    Providers report failures inside a 200 body as well as by status code:
    a top-level ``error`` with no choices, or an ``error`` on the choice
    itself. Both are raised rather than silently returning empty text.
    """
    if not data.get("choices"):
        if "error" in data:
            raise ProviderError(f"200 with error body from {url}: {json.dumps(data['error'])[:500]}")
        raise ProviderError(f"no choices in response from {url}: {json.dumps(data)[:500]}")
    choice = data["choices"][0]
    if choice.get("error"):
        raise ProviderError(f"choice error from {url}: {json.dumps(choice['error'])[:500]}")
    content = (choice.get("message") or {}).get("content")
    return (content or ""), choice.get("finish_reason")


def _usage(data: dict) -> dict:
    usage = data.get("usage") or {}
    return {
        "input": usage.get("prompt_tokens", 0),
        "output": usage.get("completion_tokens", 0),
    }


# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------


class _ChatCompletionsClient(LLMClient):
    """Shared request/response handling for OpenAI-shaped chat endpoints."""

    BASE_URL = ""

    def __init__(
        self,
        spec: ModelSpec,
        api_key: str,
        cost_guard: CostGuard | None,
        rate_limiter: "RateLimiter | None" = None,
    ) -> None:
        self.spec = spec
        self.model_id = spec.model_id
        self.api_key = api_key
        self.cost_guard = cost_guard
        self.rate_limiter = rate_limiter or RateLimiter()

    def _body(self, system: str, prompt: str, max_tokens: int, temperature: float | None) -> dict:
        """Build the request, sending only parameters this model accepts."""
        payload: dict[str, Any] = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            self.spec.token_param: max_tokens,
        }
        if temperature is not None and self.spec.supports_temperature:
            payload["temperature"] = temperature
        payload.update(self.spec.extra_body)
        return payload

    def _routing(self, data: dict) -> dict:
        return {}

    def complete(
        self, system: str, prompt: str, max_tokens: int, temperature: float | None
    ) -> LLMResponse:
        payload = self._body(system, prompt, max_tokens, temperature)
        if self.cost_guard is not None:
            self.cost_guard.check_before_call(
                self.spec, len(system) + len(prompt), max_tokens
            )
        self.rate_limiter.wait()
        data = post_with_retries(
            self.BASE_URL, {"Authorization": f"Bearer {self.api_key}"}, payload
        )
        content, finish_reason = _extract_message(data, self.BASE_URL)
        usage = _usage(data)
        reported = (data.get("usage") or {}).get("cost")
        if self.cost_guard is not None:
            self.cost_guard.charge(self.spec, usage, reported)
        return LLMResponse(
            model_string=data.get("model", self.model_id),  # AS RETURNED
            raw_response=content,
            token_usage=usage,
            request_params={
                # What was actually sent, so the disclosure is derived from
                # the run rather than from intent.
                "max_tokens": max_tokens,
                "token_param": self.spec.token_param,
                "temperature": payload.get("temperature"),
                "temperature_supported": self.spec.supports_temperature,
                "extra_body": self.spec.extra_body,
                **self._routing(data),
            },
            finish_reason=finish_reason,
            provider_call_id=data.get("id"),
            reported_cost_usd=float(reported) if reported is not None else None,
        )


class OpenRouterClient(_ChatCompletionsClient):
    """Claude models via OpenRouter (OpenAI-compatible chat completions).

    Routing is pinned to Anthropic with fallbacks disabled, so the model
    that served each call is fixed rather than load-balanced across
    providers. ``require_parameters`` additionally makes an unsupported
    parameter an error rather than a silent drop. The serving provider and
    the per-call cost OpenRouter reports are preserved for the section 3.4
    disclosure and for post-run reconciliation.
    """

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
    PROVIDER_PIN = {
        "order": ["anthropic"],
        "allow_fallbacks": False,
        "require_parameters": True,
    }

    def __init__(
        self,
        spec: ModelSpec | str,
        api_key: str | None = None,
        cost_guard: CostGuard | None = None,
        rate_limiter: RateLimiter | None = None,
    ) -> None:
        if isinstance(spec, str):  # tolerate a bare model id
            spec = next(
                (s for s in MODEL_SPECS.values() if s.model_id == spec),
                ModelSpec(model_id=spec, role="unknown", supports_temperature=True),
            )
        key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        if not key:
            raise ValueError("OPENROUTER_API_KEY not set")
        super().__init__(
            spec,
            key,
            cost_guard,
            rate_limiter or RateLimiter(OPENROUTER_MIN_INTERVAL_SECONDS),
        )

    def _body(self, system: str, prompt: str, max_tokens: int, temperature: float | None) -> dict:
        payload = super()._body(system, prompt, max_tokens, temperature)
        payload["provider"] = dict(self.PROVIDER_PIN)
        return payload

    def _routing(self, data: dict) -> dict:
        return {"routing": data.get("provider"), "provider_pin": self.PROVIDER_PIN}


class OpenAICompatClient(_ChatCompletionsClient):
    """OpenAI-compatible chat completions for direct keys (OpenAI, DeepSeek).

    The same class serves both providers; base_url, key and request dialect
    come from the ModelSpec.
    """

    def __init__(
        self,
        spec: ModelSpec | str,
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1/chat/completions",
        env_var: str = "OPENAI_API_KEY",
        cost_guard: CostGuard | None = None,
        rate_limiter: RateLimiter | None = None,
    ) -> None:
        if isinstance(spec, str):
            spec = next(
                (s for s in MODEL_SPECS.values() if s.model_id == spec),
                ModelSpec(model_id=spec, role="unknown", supports_temperature=True),
            )
        key = api_key or os.environ.get(env_var, "")
        if not key:
            raise ValueError(f"{env_var} not set")
        super().__init__(spec, key, cost_guard, rate_limiter)
        self.BASE_URL = base_url
        self.base_url = base_url  # kept for callers that inspect it

    @classmethod
    def for_openai(
        cls,
        spec: ModelSpec | str = LUNA,
        api_key: str | None = None,
        cost_guard: CostGuard | None = None,
    ) -> "OpenAICompatClient":
        return cls(
            spec,
            api_key=api_key,
            base_url="https://api.openai.com/v1/chat/completions",
            env_var="OPENAI_API_KEY",
            cost_guard=cost_guard,
        )

    @classmethod
    def for_deepseek(
        cls,
        spec: ModelSpec | str = DEEPSEEK,
        api_key: str | None = None,
        cost_guard: CostGuard | None = None,
    ) -> "OpenAICompatClient":
        return cls(
            spec,
            api_key=api_key,
            base_url="https://api.deepseek.com/v1/chat/completions",
            env_var="DEEPSEEK_API_KEY",
            cost_guard=cost_guard,
        )


@dataclass
class Clients:
    """The four benchmark clients plus the guard they share."""

    generator_a: LLMClient  # Sonnet 5 via OpenRouter
    generator_b: LLMClient  # DeepSeek direct
    judge: LLMClient  # Haiku 4.5 via OpenRouter
    robustness: LLMClient  # GPT-5.6 Luna direct
    cost_guard: CostGuard


def default_clients(
    ceiling_usd: float = 8.0,
    soft_fraction: float = 0.9,
    openrouter_interval: float = OPENROUTER_MIN_INTERVAL_SECONDS,
) -> Clients:
    """Construct the four benchmark clients with one shared cost guard.

    Sonnet + Haiku via OpenRouter; DeepSeek + Luna via direct keys.
    Raises ValueError immediately if any needed env var is missing, so
    configuration problems surface before any spend.

    The two OpenRouter clients get SEPARATE throttles because the rate
    limit is per model, not per account: pacing them together would halve
    the throughput each is entitled to.
    """
    guard = CostGuard(ceiling_usd, soft_fraction=soft_fraction)
    return Clients(
        generator_a=OpenRouterClient(
            SONNET, cost_guard=guard, rate_limiter=RateLimiter(openrouter_interval)
        ),
        generator_b=OpenAICompatClient.for_deepseek(DEEPSEEK, cost_guard=guard),
        judge=OpenRouterClient(
            HAIKU, cost_guard=guard, rate_limiter=RateLimiter(openrouter_interval)
        ),
        robustness=OpenAICompatClient.for_openai(LUNA, cost_guard=guard),
        cost_guard=guard,
    )
