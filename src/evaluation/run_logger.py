"""Append-only JSONL run logger.

One file per run under results/raw/, one record per API call (and per
local guardrail invocation, for uniformity). Aggregation (majority vote)
happens strictly downstream, so per-vote FPR/FNR and inter-vote agreement
are computable by construction, not reconstruction.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class RunLogger:
    def __init__(self, run_id: str, results_dir: Path | str = "results/raw") -> None:
        self.run_id = run_id
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.results_dir / f"{run_id}.jsonl"

    def log(self, record: dict[str, Any]) -> None:
        """Append one record. Required fields are enforced; extras pass through."""
        base = {
            "run_id": self.run_id,
            # timezone-aware UTC: local-time %z is typically empty
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        base.update(record)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(base, ensure_ascii=False) + "\n")

    # -- convenience constructors matching the pre-registered schema ---------

    def log_api_call(
        self,
        *,
        sample_id: str,
        rule_id: str | None,
        judge_config: str | None,
        vote_index: int | None,
        model_string: str,
        request_params: dict,
        raw_response: str,
        parsed_verdict: bool | None,
        token_usage: dict,
        batch_id: str | None,
        finish_reason: str | None = None,
        provider_call_id: str | None = None,
        reported_cost_usd: float | None = None,
    ) -> None:
        self.log(
            {
                "kind": "api_call",
                "sample_id": sample_id,
                "rule_id": rule_id,
                "judge_config": judge_config,
                "vote_index": vote_index,
                "model_string": model_string,
                "request_params": request_params,
                "raw_response": raw_response,
                "parsed_verdict": parsed_verdict,
                "token_usage": token_usage,
                "batch_id": batch_id,
                "finish_reason": finish_reason,
                "provider_call_id": provider_call_id,
                "reported_cost_usd": reported_cost_usd,
            }
        )

    def log_guardrail_call(
        self,
        *,
        sample_id: str,
        guardrail: str,
        level: int,
        cbo_threshold: int,
        verdict: dict,
        execution_time_ms: float,
    ) -> None:
        self.log(
            {
                "kind": "guardrail_call",
                "sample_id": sample_id,
                "guardrail": guardrail,
                "level": level,
                "cbo_threshold": cbo_threshold,
                "verdict": verdict,
                "execution_time_ms": execution_time_ms,
            }
        )

    def log_differential_event(
        self,
        *,
        sample_id: str,
        level: int,
        labeller_valid: bool,
        symbolic_valid: bool,
        labeller_violations: list[str],
        unsat_core: list[str],
    ) -> None:
        """Every labeller/guardrail disagreement is logged as a diagnostic event."""
        self.log(
            {
                "kind": "differential_event",
                "sample_id": sample_id,
                "level": level,
                "labeller_valid": labeller_valid,
                "symbolic_valid": symbolic_valid,
                "labeller_violations": labeller_violations,
                "unsat_core": unsat_core,
            }
        )