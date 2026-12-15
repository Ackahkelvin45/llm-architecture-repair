"""Top up the one short benchmark cell under an extended attempt budget.

    /usr/local/bin/python3 scripts/top_up_cell.py --run-id run-20260913-015029 \
        --cell deepseek/hexagonal/3/omitted --max-attempts 30 --ceiling 1.00

This is a DISCLOSED post-hoc deviation from the pre-registered design. The
cell's original attempt budget (15 pooled attempts for five samples) was
exhausted with 2 accepted; this script generates further attempts for that
cell only, under the same prompt, the same intake rule and the same
generator, until the cell holds five samples or the extended budget is
spent. Nothing else in the frozen benchmark is touched, and the script
checks that every pre-existing sample file is byte-identical afterwards.

The exclusion log is MERGED, not overwritten: the original attempt records
stay, the new attempts are appended, and a top-up record is written to
``benchmark/top_up.json`` with the date, attempt counts and spend. Sample
indices continue from the cell's last attempt index so no sample id in the
run log is reused.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import GenerationRunner, load_samples  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from neural import live_clients as lc  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from run_benchmark import reconcile_cost  # noqa: E402

SAMPLES_PER_CELL = 5


def tree_hash(root: Path, skip: set[str]) -> dict[str, str]:
    out = {}
    for f in sorted(root.rglob("*")):
        if f.is_file() and f.name not in skip:
            out[str(f.relative_to(root))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--cell", required=True, help="generator/pattern/level/stated|omitted")
    ap.add_argument("--max-attempts", type=int, default=30)
    ap.add_argument("--ceiling", type=float, default=1.0, help="ceiling for THIS script's spend")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    generator, pattern, level, cond = args.cell.split("/")
    level = int(level)
    stated = cond == "stated"
    cell_name = f"{generator}-{pattern}-L{level}-{cond}"

    artifacts = ROOT / "artifacts" / args.run_id
    bench = artifacts / "benchmark"
    samples = load_samples(bench)
    have = [s for s in samples if (s.generator, s.pattern, s.level, s.constraints_stated) == (generator, pattern, level, stated)]
    need = SAMPLES_PER_CELL - len(have)
    excl = json.loads((bench / "exclusions.json").read_text())
    prior_attempts = [a for a in excl["attempt_log"] if a["sample_id"].startswith(cell_name + "-")]
    last_index = max(int(a["sample_id"].rsplit("-", 1)[1]) for a in prior_attempts) if prior_attempts else -1
    print(f"cell {cell_name}: {len(have)} frozen, need {need}; {len(prior_attempts)} prior attempts, "
          f"last index {last_index}; extended budget {args.max_attempts}")
    if need <= 0:
        print("cell already full; nothing to do")
        return 0
    if args.dry_run:
        return 0

    before = tree_hash(bench, skip={"manifest.json", "exclusions.json", "top_up.json"})

    logger = RunLogger(args.run_id, results_dir=ROOT / "results" / "raw")
    spent_before = reconcile_cost(logger.path)["total_usd"]
    clients = lc.default_clients(ceiling_usd=spent_before + args.ceiling, soft_fraction=1.0)
    clients.cost_guard.spent_usd = spent_before
    client = clients.generator_a if generator == "claude" else clients.generator_b
    runner = GenerationRunner(client, logger, artifacts)

    t0 = time.time()
    fresh = runner.generate_cell(
        generator=generator, pattern=pattern, level=level, constraints_stated=stated,
        n_samples=need, start_index=last_index + 1, max_attempts=args.max_attempts,
    )
    spent_after = reconcile_cost(logger.path)["total_usd"]
    print(f"accepted {len(fresh)} of {runner.cell_summaries[-1]['attempts']} attempts in "
          f"{time.time() - t0:.0f}s; spend ${spent_after - spent_before:.4f}")

    # merge logs: originals first, new attempts appended
    runner.exclusions = excl["exclusions"] + runner.exclusions
    runner.attempt_log = excl["attempt_log"] + runner.attempt_log
    summary = dict(runner.cell_summaries[-1], top_up=True)
    runner.cell_summaries = excl["cell_summaries"] + [summary]
    runner.persist(samples + fresh)

    after = tree_hash(bench, skip={"manifest.json", "exclusions.json", "top_up.json"})
    changed = [k for k in before if before[k] != after.get(k)]
    if changed:
        raise SystemExit(f"PRE-EXISTING FILES CHANGED: {changed[:5]}")
    record = {
        "date": time.strftime("%Y-%m-%d"),
        "cell": cell_name,
        "frozen_before": len(have),
        "accepted": len(fresh),
        "new_sample_ids": [s.sample_id for s in fresh],
        "attempts": summary["attempts"],
        "prior_attempts": len(prior_attempts),
        "extended_budget": args.max_attempts,
        "spend_usd": round(spent_after - spent_before, 4),
        "reason": "pre-registered 15-attempt budget exhausted with 2 accepted; budget extended post hoc "
                  "for this cell only, same prompt, same intake rule, same generator (disclosed in section 3.4)",
    }
    (bench / "top_up.json").write_text(json.dumps(record, indent=2))
    print(json.dumps(record, indent=2))
    print(f"benchmark now {len(samples) + len(fresh)} samples; pre-existing files verified unchanged")
    return 0 if len(fresh) == need else 2


if __name__ == "__main__":
    raise SystemExit(main())
