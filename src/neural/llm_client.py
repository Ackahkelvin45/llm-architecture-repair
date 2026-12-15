"""LLM client interface with a mock implementation.

The real clients (Anthropic Batch API, DeepSeek, OpenAI) implement the same
``LLMClient`` protocol, so every runner is developed and tested against the
mock and switches to live clients by configuration alone. All calls flow
through the RunLogger with the pre-registered JSONL schema.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from evaluation.run_logger import RunLogger


@dataclass
class LLMResponse:
    model_string: str  # the model field AS RETURNED by the provider
    raw_response: str
    token_usage: dict  # {"input": int, "output": int}
    request_params: dict = field(default_factory=dict)
    # Provider bookkeeping, populated by the live clients and logged so the
    # run can be reconciled call-by-call against the provider's own records
    # (section 3.4). The mock leaves them at their defaults.
    finish_reason: str | None = None
    provider_call_id: str | None = None  # e.g. OpenRouter "gen-..." id
    reported_cost_usd: float | None = None  # provider-reported, not estimated

    @property
    def truncated(self) -> bool:
        """The provider stopped at the token cap rather than finishing.

        A truncated generation yields malformed code, and a truncated judge
        response yields an unparseable vote; both must be distinguished from
        a genuine convention failure.
        """
        return self.finish_reason == "length"


class LLMClient:
    """Protocol: one call, one response. Batch submission is a detail of
    the live clients; the mock executes synchronously."""

    model_id: str

    def complete(self, system: str, prompt: str, max_tokens: int, temperature: float | None) -> LLMResponse:
        raise NotImplementedError


class MockClient(LLMClient):
    """Deterministic mock: returns canned responses keyed by a callable.

    Used for all development and testing; the response's model_string is
    the pinned model ID so logging paths are identical to live runs.
    """

    def __init__(
        self,
        model_id: str,
        responder,
        token_cost: tuple[int, int] = (1200, 180),
    ) -> None:
        self.model_id = model_id
        self.responder = responder  # callable(system, prompt) -> str
        self.token_cost = token_cost

    def complete(self, system: str, prompt: str, max_tokens: int, temperature: float | None) -> LLMResponse:
        return LLMResponse(
            model_string=self.model_id,
            raw_response=self.responder(system, prompt),
            token_usage={"input": self.token_cost[0], "output": self.token_cost[1]},
            request_params={"max_tokens": max_tokens, "temperature": temperature},
        )


def _first_meaningful_line(raw_response: str) -> str:
    """Strip markdown emphasis (only when NOT flanked by word characters, so
    underscores inside words like does_not_qualify survive), fences and a
    leading 'Verdict:' label, then return the first non-empty line,
    uppercased."""
    for line in raw_response.splitlines():
        cleaned = line.strip()
        cleaned = re.sub(r"(?<!\w)[*_`]+([^*_`]+?)[*_`]+(?!\w)", r"\1", cleaned)
        cleaned = re.sub(r"^verdict\s*:\s*", "", cleaned, flags=re.I)
        cleaned = cleaned.strip()
        if cleaned:
            return cleaned.upper()
    return ""


def parse_verdict(raw_response: str) -> bool | None:
    """Parse a judge response to a verdict. True = VALID, False = VIOLATION,
    None = unparseable (logged and counted as an invalid judgment).

    Robust to markdown emphasis, fenced output, 'Verdict:' prefixes and
    trailing justification on the same line: the FIRST match of
    VALID or VIOLATION on the first meaningful line decides. Note
    'VALID: no violation found' parses as VALID because VALID appears first.
    """
    line = _first_meaningful_line(raw_response)
    match = re.search(r"\b(VALID|VIOLATION)\b", line, re.I)
    if match is None:
        return None
    return match.group(1).upper() == "VALID"


def parse_qualification(raw_response: str) -> bool | None:
    """Parse the hybrid stage-2 rubric response. True = QUALIFIES.

    The negative form is checked FIRST because it contains the substring
    'QUALIF'. Robust to markdown emphasis and 'Verdict:' prefixes.
    """
    line = _first_meaningful_line(raw_response)
    if re.search(r"\bDOES[ _\-]NOT[ _\-]QUALIF(Y|IES)\b", line, re.I):
        return False
    if re.search(r"\bQUALIFIES\b", line, re.I):
        return True
    return None


class BatchRunner:
    """Runs a list of (system, prompt) jobs through a client, logging every
    call. Live implementations submit to the provider's Batch API and poll;
    the mock completes synchronously. Vote index is recorded per call so
    per-vote analysis is computable by construction."""

    def __init__(self, client: LLMClient, logger: RunLogger, batch_id: str) -> None:
        self.client = client
        self.logger = logger
        self.batch_id = batch_id

    def run(
        self,
        jobs: list[dict],
        temperature: float = 1.0,
        max_tokens: int = 1024,
    ) -> list[LLMResponse]:
        """jobs: [{sample_id, rule_id, judge_config, vote_index, system,
        prompt, parser?}]. ``parser`` is an optional callable applied to the
        raw response for the logged parsed_verdict: judge calls pass
        ``parse_verdict`` (the default), hybrid stage-2 calls pass
        ``parse_qualification``, generation calls pass ``None`` so the field
        logs null explicitly (generation responses are code, not verdicts).
        Section 3.6 promises each vote is logged with its parsed verdict."""
        responses: list[LLMResponse] = []
        for job in jobs:
            response = self.client.complete(
                job["system"], job["prompt"], max_tokens, temperature
            )
            parser = job.get("parser", parse_verdict)
            parsed = parser(response.raw_response) if parser is not None else None
            self.logger.log_api_call(
                sample_id=job["sample_id"],
                rule_id=job.get("rule_id"),
                judge_config=job.get("judge_config"),
                vote_index=job.get("vote_index"),
                model_string=response.model_string,
                request_params=response.request_params,
                raw_response=response.raw_response,
                parsed_verdict=parsed,
                token_usage=response.token_usage,
                batch_id=self.batch_id,
                finish_reason=response.finish_reason,
                provider_call_id=response.provider_call_id,
                reported_cost_usd=response.reported_cost_usd,
            )
            responses.append(response)
        return responses