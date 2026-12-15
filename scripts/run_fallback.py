"""LLM fallback for the planner's failed INVERTs (natural + seeded-v2).

    .venv/bin/python scripts/run_fallback.py            # logs results/raw/repair-fallback.jsonl
    .venv/bin/python scripts/run_fallback.py --mock     # $0 echo

Shares the $10 ledger (run_summary record) and is resumable.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_repair import PROJECT_CEILING_USD, RESULTS, _records, mock_clients, spent_so_far, start_set  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from repair.fallback import run_fallback  # noqa: E402

RUN_ID = "repair-fallback"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()
    done = {r["sample_id"] for r in _records(f"{RUN_ID}.jsonl") if r.get("kind") == "fallback_episode"}
    remaining = PROJECT_CEILING_USD - (0.0 if args.mock else spent_so_far())
    guard = lc.CostGuard(remaining)
    client = mock_clients()[0] if args.mock else lc.OpenAICompatClient.for_deepseek(cost_guard=guard)
    logger = RunLogger(RUN_ID, RESULTS)
    halted = None
    try:
        for name in ("natural", "seeded-v2"):
            for s in start_set(name):
                if s.sample_id in done:
                    continue
                guard.check_soft_limit()
                rec = run_fallback(s, client)
                if rec is None:
                    continue
                rec["set"] = name
                logger.log(rec)
                print(f"{name} {s.sample_id:<60} failed={len(rec['failed_ops'])} accepted={len(rec['accepted'])} "
                      f"valid={rec['valid_repair']} ${guard.spent_usd:.3f}")
    except (lc.BudgetSoftLimit, lc.BudgetExceeded, lc.ProviderError) as exc:
        halted = str(exc)
        print(f"HALTED: {halted}")
    finally:
        logger.log({"kind": "run_summary", "mock": args.mock, "halted": halted, "guard": guard.report()})


if __name__ == "__main__":
    main()
