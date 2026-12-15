"""Rebuild frozen benchmark artefacts from a run log, without new API calls.

Generation responses are logged verbatim before they are validated, so the
log is a complete record of what each generator produced. When the intake
rule changes, or a run is interrupted before its artefacts are frozen, the
accepted samples can be reconstructed from that record instead of paid for
again.

    python3 scripts/recover_generation.py results/raw/<run-id>.jsonl \
        --artifacts artifacts/<run-id> --samples-per-cell 5

Re-validation uses the CURRENT intake rule, so a relaxed rule recovers
samples an earlier, stricter run discarded.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from benchmark.generation import (  # noqa: E402
    GenerationRunner,
    IntakeValidator,
    Sample,
)
from evaluation.run_logger import RunLogger  # noqa: E402

SAMPLE_ID = re.compile(r"^(claude|deepseek)-(.+?)-L(\d)-(stated|omitted)-(\d+)$")


def parse_sample_id(sample_id: str):
    match = SAMPLE_ID.match(sample_id or "")
    if not match:
        return None
    generator, pattern, level, stated, index = match.groups()
    return generator, pattern, int(level), stated == "stated", int(index)


def recover(log_path: Path, samples_per_cell: int) -> tuple[list[Sample], dict]:
    by_cell: dict[tuple, list[Sample]] = defaultdict(list)
    stats = {"attempts": 0, "accepted": 0, "rejected": 0, "truncated": 0}
    reasons: dict[str, int] = defaultdict(int)

    for line in log_path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("kind") != "api_call" or record.get("judge_config") != "generation":
            continue
        parsed = parse_sample_id(record.get("sample_id"))
        if not parsed:
            continue
        generator, pattern, level, stated, _index = parsed
        stats["attempts"] += 1

        if record.get("finish_reason") == "length":
            stats["truncated"] += 1
            stats["rejected"] += 1
            reasons["truncated at the token cap"] += 1
            continue

        sources = GenerationRunner._parse_files(record.get("raw_response") or "")
        result = IntakeValidator(pattern, level, stated).validate(sources)
        if not result.conforming:
            stats["rejected"] += 1
            for issue in result.issues:
                reasons[issue.split(":")[-1].strip()[:60]] += 1
            continue

        cell = (generator, pattern, level, stated)
        if len(by_cell[cell]) >= samples_per_cell:
            continue  # cell already full; keep the earliest accepted samples
        by_cell[cell].append(
            Sample(
                sample_id=record["sample_id"],
                pattern=pattern,
                level=level,
                constraints_stated=stated,
                generator=generator,
                sources=sources,
            )
        )
        stats["accepted"] += 1

    samples = [s for cell in sorted(by_cell) for s in by_cell[cell]]
    stats["cells_filled"] = sum(
        1 for cell in by_cell if len(by_cell[cell]) >= samples_per_cell
    )
    stats["cells_touched"] = len(by_cell)
    stats["reasons"] = dict(sorted(reasons.items(), key=lambda kv: -kv[1]))
    return samples, stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="results/raw/<run-id>.jsonl")
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--samples-per-cell", type=int, default=5)
    args = parser.parse_args()

    if not args.log.exists():
        print(f"No such log: {args.log}")
        return 1

    samples, stats = recover(args.log, args.samples_per_cell)
    print(f"Generation attempts in log: {stats['attempts']}")
    print(f"  accepted under the current intake rule: {stats['accepted']}")
    print(f"  rejected: {stats['rejected']} (of which truncated: {stats['truncated']})")
    for reason, count in list(stats["reasons"].items())[:8]:
        print(f"      {count:4d}  {reason}")
    print(f"  cells touched: {stats['cells_touched']}, "
          f"filled to {args.samples_per_cell}: {stats['cells_filled']}")

    if not samples:
        print("Nothing to recover.")
        return 1

    runner = GenerationRunner.__new__(GenerationRunner)  # persist() needs no client
    runner.artifacts_dir = args.artifacts
    runner.exclusions = []
    runner.attempt_log = []
    runner.cell_summaries = [
        {"cell": "recovered-from-log", "accepted": len(samples),
         "attempts": stats["attempts"], "attempts_per_accepted":
             round(stats["attempts"] / len(samples), 2)}
    ]
    out = runner.persist(samples)
    print(f"\nFroze {len(samples)} recovered samples to {out}")
    print("Re-run the orchestrator with the same --run-id; it will fill only "
          "the cells that are still short.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
