"""Add robustness-batch votes for samples the pre-registered subset lacks.

    PYTHONPATH=src /usr/local/bin/python3 scripts/rejudge_robustness_sample.py \
        --run-id run-20260913-015029 --sample-ids deepseek-clean_architecture-L3-stated-009

The robustness subset is every Clean Architecture sample. A sample re-parsed
under a fresh index (benchmark/repair.json) has no votes in the four
robustness batches, and the orchestrator skips that stage on resume. This
judges only the named samples, with both judges in both configurations,
under the same batch ids, so analyse_results.robustness_votes picks them
up like any other.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from benchmark.generation import load_samples  # noqa: E402
from benchmark.robustness import RobustnessRunner  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from run_benchmark import JUDGE_MAX_TOKENS, ROBUSTNESS_MAX_TOKENS, reconcile_cost  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--sample-ids", nargs="+", required=True)
    ap.add_argument("--ceiling", type=float, default=0.50)
    args = ap.parse_args()

    samples = {s.sample_id: s for s in load_samples(ROOT / "artifacts" / args.run_id / "benchmark")}
    logger = RunLogger(args.run_id, results_dir=ROOT / "results" / "raw")
    spent = reconcile_cost(logger.path)["total_usd"]
    clients = lc.default_clients(ceiling_usd=spent + args.ceiling, soft_fraction=1.0)
    clients.cost_guard.spent_usd = spent
    runner = RobustnessRunner(clients.judge, clients.robustness, logger,
                              primary_max_tokens=JUDGE_MAX_TOKENS, robustness_max_tokens=ROBUSTNESS_MAX_TOKENS)
    subset, code_of, graph_of = [], {}, {}
    for sid in args.sample_ids:
        s = samples[sid]
        subset.append({"sample_id": sid, "pattern": s.pattern, "level": s.level,
                       "generator": s.generator, "constraints_stated": s.constraints_stated})
        code_of[sid] = "\n\n".join(s.sources.values())
        graph_of[sid] = ASTDependencyExtractor(s.pattern).extract(s.sources)
    records = runner.run(subset, code_of, graph_of=graph_of)
    for r in records:
        print(f"{r.sample_id} {r.config}: valid={r.verdict} votes={r.votes}")
    print(f"spend ${reconcile_cost(logger.path)['total_usd'] - spent:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
