"""Tests for the live clients: request dialects, cost guard, retries.

Network calls are mocked by patching _post_json — no keys needed to test.
Every defect these cover was observed against the live endpoints on
2026-09-13 (see scripts/check_apis.py).
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from neural import live_clients as lc
from neural.llm_client import BatchRunner, parse_verdict
from evaluation.run_logger import RunLogger

PASS, FAIL = "PASS", "FAIL"
failures: list[str] = []


def report(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{PASS if ok else FAIL}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


FAKE_OPENROUTER_RESPONSE = {
    "id": "gen-abc123",
    "model": "anthropic/claude-sonnet-5",
    "choices": [{"message": {"content": "VALID\nno violation."}, "finish_reason": "stop"}],
    "usage": {"prompt_tokens": 1200, "completion_tokens": 180, "cost": 0.0042},
    "provider": "Anthropic",
}


class _Patch:
    """Swap lc._post_json for the duration of a block."""

    def __init__(self, fake):
        self.fake = fake

    def __enter__(self):
        self.original = lc._post_json
        lc._post_json = self.fake
        return self

    def __exit__(self, *exc):
        lc._post_json = self.original


def _http_error(code: int, body: str = "{}", headers: dict | None = None):
    return urllib.error.HTTPError(
        url="https://example.test", code=code, msg="err",
        hdrs=headers or {}, fp=io.BytesIO(body.encode()),
    )


# ---------------------------------------------------------------------------
# Request dialects — each model rejects a different parameter
# ---------------------------------------------------------------------------


def test_sonnet_omits_temperature() -> None:
    """Sonnet 5 is not in OpenRouter's temperature-supporting list."""
    captured = {}

    def fake(url, headers, payload, timeout=180):
        captured.update(payload=payload, url=url, headers=headers)
        return FAKE_OPENROUTER_RESPONSE

    with _Patch(fake):
        client = lc.OpenRouterClient(lc.SONNET, api_key="k", rate_limiter=lc.RateLimiter())
        client.complete("sys", "p", 8192, 1.0)  # caller asks for temperature 1.0

    ok = "temperature" not in captured["payload"] and captured["payload"]["max_tokens"] == 8192
    report("sonnet: temperature dropped, max_tokens sent", ok, f"payload={captured['payload']}")


def test_haiku_sends_temperature() -> None:
    captured = {}

    def fake(url, headers, payload, timeout=180):
        captured.update(payload=payload)
        return FAKE_OPENROUTER_RESPONSE

    with _Patch(fake):
        client = lc.OpenRouterClient(lc.HAIKU, api_key="k", rate_limiter=lc.RateLimiter())
        client.complete("sys", "p", 1024, 1.0)

    report("haiku: temperature 1.0 sent", captured["payload"].get("temperature") == 1.0,
           f"payload={captured['payload']}")


def test_luna_dialect() -> None:
    """Luna 400s on temperature AND on max_tokens (both verified live)."""
    captured = {}

    def fake(url, headers, payload, timeout=180):
        captured.update(payload=payload, url=url)
        return {
            "id": "chatcmpl-1",
            "model": "gpt-5.6-luna",
            "choices": [{"message": {"content": "VIOLATION\nx"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 900, "completion_tokens": 30},
        }

    with _Patch(fake):
        client = lc.OpenAICompatClient.for_openai(lc.LUNA, api_key="k")
        resp = client.complete("sys", "p", 4096, 1.0)

    payload = captured["payload"]
    ok = (
        "temperature" not in payload
        and "max_tokens" not in payload
        and payload["max_completion_tokens"] == 4096
        and payload.get("reasoning_effort") == "low"
        and "api.openai.com" in captured["url"]
    )
    report("luna: no temperature, max_completion_tokens, reasoning_effort", ok, f"payload={payload}")
    report("luna: response parsed", parse_verdict(resp.raw_response) is False)


def test_deepseek_dialect() -> None:
    """Thinking is on by default and eats the token budget; sent explicitly."""
    captured = {}

    def fake(url, headers, payload, timeout=180):
        captured.update(payload=payload, url=url)
        return {
            "id": "ds-1",
            "model": "deepseek-flash",
            "choices": [{"message": {"content": "code"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 900, "completion_tokens": 600},
        }

    with _Patch(fake):
        client = lc.OpenAICompatClient.for_deepseek(lc.DEEPSEEK, api_key="k")
        resp = client.complete("sys", "p", 8192, None)

    ok = (
        "api.deepseek.com" in captured["url"]
        and captured["payload"]["model"] == "deepseek-flash"
        and captured["payload"].get("thinking") == {"type": "disabled"}
        and "temperature" not in captured["payload"]  # caller passed None
    )
    report("deepseek: current model id pinned, thinking sent explicitly", ok,
           f"payload={captured['payload']}")
    report("deepseek: no provider cost reported -> None", resp.reported_cost_usd is None)


def test_openrouter_routing_pinned() -> None:
    captured = {}

    def fake(url, headers, payload, timeout=180):
        captured.update(payload=payload)
        return FAKE_OPENROUTER_RESPONSE

    with _Patch(fake):
        client = lc.OpenRouterClient(lc.HAIKU, api_key="k", rate_limiter=lc.RateLimiter())
        resp = client.complete("sys", "p", 1024, 1.0)

    provider = captured["payload"].get("provider", {})
    ok = provider.get("order") == ["anthropic"] and provider.get("allow_fallbacks") is False
    report("openrouter: routing pinned to anthropic, fallbacks off", ok, f"provider={provider}")
    ok = (
        resp.model_string == "anthropic/claude-sonnet-5"  # AS RETURNED, not as requested
        and resp.provider_call_id == "gen-abc123"
        and resp.reported_cost_usd == 0.0042
        and resp.finish_reason == "stop"
    )
    report("openrouter: model string, call id, cost and finish reason captured", ok,
           f"resp={resp}")


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


def test_error_in_200_body() -> None:
    with _Patch(lambda *a, **k: {"error": {"code": 502, "message": "upstream down"}}):
        client = lc.OpenRouterClient(lc.HAIKU, api_key="k", rate_limiter=lc.RateLimiter())
        try:
            client.complete("sys", "p", 1024, 1.0)
            report("200 body carrying an error raises", False)
        except lc.ProviderError:
            report("200 body carrying an error raises", True)


def test_null_content() -> None:
    body = {
        "id": "gen-x",
        "model": "anthropic/claude-haiku-4.5",
        "choices": [{"message": {"content": None}, "finish_reason": "length"}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 1024},
    }
    with _Patch(lambda *a, **k: body):
        client = lc.OpenRouterClient(lc.HAIKU, api_key="k", rate_limiter=lc.RateLimiter())
        resp = client.complete("sys", "p", 1024, 1.0)
    ok = resp.raw_response == "" and resp.truncated
    report("null content returns empty text flagged as truncated", ok, f"resp={resp}")


def test_retry_then_success() -> None:
    calls = {"n": 0}
    slept: list[float] = []

    def fake(url, headers, payload, timeout=180):
        calls["n"] += 1
        if calls["n"] < 3:
            raise _http_error(429, "rate limited", {"Retry-After": "0.01"})
        return FAKE_OPENROUTER_RESPONSE

    with _Patch(fake):
        data = lc.post_with_retries("https://x.test", {}, {}, sleep=slept.append)
    ok = calls["n"] == 3 and data["id"] == "gen-abc123" and len(slept) == 2
    report("429 retried then succeeds, Retry-After honoured", ok,
           f"calls={calls['n']} slept={slept}")


def test_no_retry_on_client_error() -> None:
    calls = {"n": 0}

    def fake(url, headers, payload, timeout=180):
        calls["n"] += 1
        raise _http_error(400, '{"error":{"message":"bad param"}}')

    with _Patch(fake):
        try:
            lc.post_with_retries("https://x.test", {}, {}, sleep=lambda d: None)
            report("400 is not retried", False)
        except lc.ProviderError:
            report("400 is not retried", calls["n"] == 1, f"calls={calls['n']}")


def test_rate_limit_reset_header() -> None:
    """OpenRouter signals the wait with an epoch-ms reset, not Retry-After."""
    import time as _t

    headers = {"X-RateLimit-Reset": str(int((_t.time() + 20) * 1000))}
    delay = lc._backoff_delay(1, headers)
    report("X-RateLimit-Reset drives the wait", 19 < delay < 23, f"delay={delay}")


def test_rate_limiter_paces_calls() -> None:
    slept: list[float] = []
    limiter = lc.RateLimiter(0.5, sleep=slept.append)
    for _ in range(3):
        limiter.wait()
    ok = len(slept) == 2 and all(0 < d <= 0.5 for d in slept)
    report("rate limiter paces successive calls", ok, f"slept={slept}")


# ---------------------------------------------------------------------------
# Cost guard
# ---------------------------------------------------------------------------


def test_guard_halts_before_call() -> None:
    """The ceiling must not be crossed by a call that was already paid for."""
    calls = {"n": 0}

    def fake(url, headers, payload, timeout=180):
        calls["n"] += 1
        return FAKE_OPENROUTER_RESPONSE

    with _Patch(fake):
        guard = lc.CostGuard(ceiling_usd=0.001)
        guard.spent_usd = 0.0009
        client = lc.OpenRouterClient(
            lc.HAIKU, api_key="k", cost_guard=guard, rate_limiter=lc.RateLimiter()
        )
        try:
            client.complete("sys", "p" * 4000, 1024, 1.0)
            report("guard halts BEFORE the network call", False)
        except lc.BudgetExceeded:
            report("guard halts BEFORE the network call", calls["n"] == 0, f"calls={calls['n']}")


def test_guard_prefers_reported_cost() -> None:
    with _Patch(lambda *a, **k: FAKE_OPENROUTER_RESPONSE):
        guard = lc.CostGuard(ceiling_usd=10.0)
        client = lc.OpenRouterClient(
            lc.HAIKU, api_key="k", cost_guard=guard, rate_limiter=lc.RateLimiter()
        )
        client.complete("sys", "p", 1024, 1.0)
    ok = abs(guard.spent_usd - 0.0042) < 1e-9 and guard.estimated_only_calls == 0
    report("guard charges the provider's reported cost", ok, f"report={guard.report()}")

    guard2 = lc.CostGuard(ceiling_usd=10.0)
    guard2.charge(lc.DEEPSEEK, {"input": 1_000_000, "output": 0})
    ok = abs(guard2.spent_usd - 0.3) < 1e-9 and guard2.estimated_only_calls == 1
    report("guard falls back to rates and counts the fallback", ok, f"report={guard2.report()}")


def test_soft_limit() -> None:
    guard = lc.CostGuard(ceiling_usd=1.0, soft_fraction=0.9)
    guard.spent_usd = 0.5
    guard.check_soft_limit()  # must not raise
    guard.spent_usd = 0.91
    try:
        guard.check_soft_limit()
        report("soft limit stops new samples", False)
    except lc.BudgetSoftLimit:
        report("soft limit stops new samples", True)


def test_rates_match_published() -> None:
    """Rates are the live published figures, verified 2026-09-13."""
    expected = {
        "anthropic/claude-sonnet-5": (2.0, 10.0),
        "anthropic/claude-haiku-4.5": (1.0, 5.0),
        "deepseek-flash": (0.3, 1.2),
        "gpt-5.6-luna": (0.2, 1.2),
    }
    ok = all(lc.RATES_PER_MTOKEN.get(m) == r for m, r in expected.items())
    report("rate table matches published rates", ok, f"table={lc.RATES_PER_MTOKEN}")


def test_missing_key_raises() -> None:
    import os

    saved = os.environ.pop("OPENROUTER_API_KEY", None)
    try:
        lc.OpenRouterClient(lc.SONNET, api_key="")
        report("missing key raises ValueError", False)
    except ValueError:
        report("missing key raises ValueError", True)
    finally:
        if saved is not None:
            os.environ["OPENROUTER_API_KEY"] = saved


def test_live_client_through_batchrunner() -> None:
    """Live clients slot into the pipeline and log the provider bookkeeping."""
    with _Patch(lambda *a, **k: FAKE_OPENROUTER_RESPONSE):
        with tempfile.TemporaryDirectory() as tmp:
            logger = RunLogger("live-test", results_dir=Path(tmp))
            client = lc.OpenRouterClient(lc.HAIKU, api_key="k", rate_limiter=lc.RateLimiter())
            runner = BatchRunner(client, logger, batch_id="test")
            runner.run([{
                "sample_id": "s1", "rule_id": None, "judge_config": "N-Raw",
                "vote_index": 0, "system": "sys", "prompt": "p",
            }])
            line = json.loads(logger.path.read_text().splitlines()[0])
    ok = (
        line["model_string"] == "anthropic/claude-sonnet-5"
        and line["parsed_verdict"] is True
        and line["provider_call_id"] == "gen-abc123"
        and line["reported_cost_usd"] == 0.0042
        and line["finish_reason"] == "stop"
    )
    report("BatchRunner logs model string, call id, cost and finish reason", ok, f"line={line}")


if __name__ == "__main__":
    test_sonnet_omits_temperature()
    test_haiku_sends_temperature()
    test_luna_dialect()
    test_deepseek_dialect()
    test_openrouter_routing_pinned()
    test_error_in_200_body()
    test_null_content()
    test_retry_then_success()
    test_no_retry_on_client_error()
    test_rate_limit_reset_header()
    test_rate_limiter_paces_calls()
    test_guard_halts_before_call()
    test_guard_prefers_reported_cost()
    test_soft_limit()
    test_rates_match_published()
    test_missing_key_raises()
    test_live_client_through_batchrunner()
    print()
    if failures:
        print(f"{len(failures)} FAILED: {failures}")
        raise SystemExit(1)
    print("Live client tests passed.")
