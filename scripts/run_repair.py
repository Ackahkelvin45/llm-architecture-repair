"""Run the RQ4 repair experiment (pilot or main).

    .venv/bin/python scripts/run_repair.py --run-id repair-pilot --limit 10 --repeats 1
    .venv/bin/python scripts/run_repair.py --run-id repair-main --repeats 3
    .venv/bin/python scripts/run_repair.py --run-id repair-dry --mock   # $0, no keys
    .venv/bin/python scripts/run_repair.py --run-id repair-seeded-v2 --set seeded-v2 --repeats 1
    .venv/bin/python scripts/run_repair.py --run-id repair-infeasible --set infeasible --repeats 1

Sets: natural = the 58 exception-aware violators of the frozen benchmark;
seeded-v2 = the planner-SAT mutants of artifacts/seeded-v2; infeasible = its
planner-UNSAT mutants (what an LLM does when no legitimate repair exists).

Order is repeat -> sample -> arm, so a budget halt cuts all arms evenly.
Resumable: episodes already logged under the run id are skipped.

Budget: the $10 PROJECT ceiling is shared by every run. Each run's spend
is logged in a run_summary record (written even on a halt or Ctrl-C), and
a new run's guard gets only what is left, so separate runs cannot jointly
overspend. Episodes cut off by the guard are not logged and are re-run on
resume; their calls still count in run_summary.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from benchmark.generation import load_samples  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from neural.llm_client import MockClient  # noqa: E402
from repair.loop import ARMS, EXTRA_ARMS, run_episode, violating_samples  # noqa: E402
from repair.planner import plan_sample  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
RESULTS = ROOT / "results" / "raw"
SEEDED = ROOT / "artifacts" / "seeded-v2"
# B3 held-out replication lives in its own tree so the thesis results stay untouched
B3 = ROOT / "b3"
B3_BENCH = B3 / "artifacts" / "b3-gen" / "benchmark"
B3_RESULTS = B3 / "results" / "raw"
PROJECT_CEILING_USD = 26.0  # raised from 10.0 on 2026-11-06 for the multi-violation LLM runs (Kelvin self-funded, stage 1 ≈ $2, stage 2 ≈ $4); raised from 16.0 on 2027-01-01 for B3 (repair ≈ $3; generation capped separately by run_benchmark --ceiling 7)


def start_set(name: str):
    if name == "natural":
        return violating_samples(load_samples(BENCH))
    if name == "b3":
        return violating_samples(load_samples(B3_BENCH))
    if name == "b3-dryrun":  # discarded pilot programs, never part of the B3 set
        return violating_samples(load_samples(B3 / "artifacts" / "b3-dryrun" / "benchmark"))
    if name == "chain-live":
        return load_samples(ROOT / "artifacts" / "seeded-chain-live")
    if name in ("seeded-v3-multi", "seeded-v3-multi-renamed"):
        return load_samples(ROOT / "artifacts" / name)
    want = "sat" if name == "seeded-v2" else "unsat"
    return [s for s in load_samples(SEEDED) if plan_sample(s)[0].status == want]


def pilot_cost_per_episode() -> float:
    recs = list(_records("repair-pilot.jsonl"))
    spent = sum(r["guard"]["spent_usd"] for r in recs if r.get("kind") == "run_summary")
    n = sum(r.get("kind") == "repair_episode" for r in recs)
    return spent / n if n else 0.01


def _records(pattern: str, root: Path = RESULTS):
    for path in sorted(root.glob(pattern)):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield json.loads(line)


def spent_so_far() -> float:
    # one project ledger across the thesis runs and the B3 tree
    return sum(r["guard"]["spent_usd"] for root in (RESULTS, B3_RESULTS) for r in _records("repair-*.jsonl", root)
               if r.get("kind") == "run_summary" and not r.get("mock"))


def mock_clients():
    """$0 dry run: the repairer echoes the program back unchanged."""

    def echo(system, prompt):
        return prompt.partition("Program:\n")[2].partition("\n\nFeedback on the program:")[0].partition("\n\nA repair planner")[0]

    return MockClient("mock-repairer", echo), MockClient("mock-judge", lambda s, p: "VIOLATION\nmock critique")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--limit", type=int, help="first N violating programs (pilot)")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS + EXTRA_ARMS)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--set", default="natural", choices=["natural", "seeded-v2", "infeasible", "chain-live", "seeded-v3-multi", "seeded-v3-multi-renamed", "b3", "b3-dryrun"])
    ap.add_argument("--ceiling", type=float, help="cap THIS run below the project remainder, so runs may proceed in parallel")
    ap.add_argument("--repairer", default="deepseek", choices=["deepseek", "haiku"], help="haiku = Claude Haiku 4.5 via OpenRouter (second model family)")
    args = ap.parse_args()
    if not args.run_id.startswith("repair-"):
        ap.error("run id must start with 'repair-' (the budget ledger reads repair-*.jsonl)")

    samples = start_set(args.set)
    if args.limit:
        samples = samples[: args.limit]
    out = B3_RESULTS if args.set.startswith("b3") else RESULTS
    if args.set.startswith("b3") and not args.run_id.startswith("repair-b3"):
        ap.error("B3 run ids must start with 'repair-b3'")
    logger = RunLogger(args.run_id, out)
    done = {
        (r["sample_id"], r["arm"], r["repeat"])
        for r in _records(f"{args.run_id}.jsonl", out) if r.get("kind") == "repair_episode"
    }

    remaining = PROJECT_CEILING_USD - (0.0 if args.mock else spent_so_far())
    if args.ceiling:
        remaining = min(remaining, args.ceiling)
    guard = lc.CostGuard(remaining)
    if args.mock:
        repairer, judge = mock_clients()
    else:
        repairer = (lc.OpenRouterClient(lc.HAIKU, cost_guard=guard) if args.repairer == "haiku"
                    else lc.OpenAICompatClient.for_deepseek(cost_guard=guard))
        judge = lc.OpenAICompatClient.for_openai(cost_guard=guard)
    planned = len(samples) * len(args.arms) * args.repeats - len(done)
    worst = planned * pilot_cost_per_episode() * 2  # pilot mean x2 safety factor
    print(f"{args.set}: {len(samples)} programs x {len(args.arms)} arms x {args.repeats} repeats; "
          f"{len(done)} episodes already done; {planned} planned, worst-case ≈ ${worst:.2f}; "
          f"${remaining:.2f} of ${PROJECT_CEILING_USD:.0f} left")
    if worst > remaining and not args.mock:
        print("worst-case estimate exceeds remaining budget; the ledger will halt cleanly if reached")

    halted = None
    try:
        for repeat in range(args.repeats):
            for sample in samples:
                for arm in args.arms:
                    if (sample.sample_id, arm, repeat) in done:
                        continue
                    guard.check_soft_limit()
                    record = run_episode(sample, arm, repeat, repairer, judge)
                    logger.log(record)
                    print(f"r{repeat} {sample.sample_id:<40} {arm:<12} rounds={record['rounds_used']} "
                          f"z3={record['z3_valid']} valid={record['valid_repair']}  ${guard.spent_usd:.3f}")
    except (lc.BudgetSoftLimit, lc.BudgetExceeded, lc.ProviderError) as exc:
        halted = str(exc)
        print(f"HALTED: {halted}")
    finally:
        logger.log({"kind": "run_summary", "mock": args.mock, "halted": halted, "guard": guard.report()})


if __name__ == "__main__":
    main()
