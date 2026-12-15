"""Re-parse benchmark samples that a parser defect stored as one file.

    /usr/local/bin/python3 scripts/repair_parsed_samples.py --run-id run-20260913-015029 \
        --sample-ids deepseek-clean_architecture-L3-stated-007 \
                     deepseek-hexagonal-L1-stated-001 deepseek-mvc-L3-omitted-003 [--dry-run]

Defect (found 2026-10-09): DeepSeek returned every module of a program in one
fenced block, each module introduced by its ``# name.py`` comment. The parser
read only the first comment, so three programs were frozen as a single file
importing siblings that did not exist. ``GenerationRunner._split_block`` now
splits such blocks. This script re-parses the SAME logged responses with the
corrected parser, re-validates them under the intake rule, and freezes them
under a fresh index in their cell so that the orchestrator's keep-first
resume rule judges them afresh instead of reusing verdicts given on the
single-file form. The superseded directories are moved aside, not deleted,
and every other sample is re-parsed and checked byte-identical.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import GenerationRunner, IntakeValidator, load_samples  # noqa: E402


def generation_responses(log_path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in log_path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("kind") == "api_call" and r.get("judge_config") == "generation":
            out.setdefault(r["sample_id"], r["raw_response"])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--sample-ids", nargs="+", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    bench = ROOT / "artifacts" / args.run_id / "benchmark"
    log_path = ROOT / "results" / "raw" / f"{args.run_id}.jsonl"
    responses = generation_responses(log_path)
    manifest = json.loads((bench / "manifest.json").read_text())
    excl = json.loads((bench / "exclusions.json").read_text())
    samples = {s.sample_id: s for s in load_samples(bench)}

    # 1. every OTHER sample must re-parse byte-identically under the fixed parser
    unchanged, changed = 0, []
    for entry in manifest:
        sid = entry["sample_id"]
        if sid in args.sample_ids:
            continue
        reparsed = GenerationRunner._parse_files(responses[sid])
        if reparsed == samples[sid].sources:
            unchanged += 1
        else:
            changed.append(sid)
    print(f"other samples re-parsed identically: {unchanged}/{len(manifest) - len(args.sample_ids)}")
    if changed:
        print("DIFFER:", changed)
        return 2

    # 2. re-parse and re-validate the targets
    plan = []
    for sid in args.sample_ids:
        entry = next(e for e in manifest if e["sample_id"] == sid)
        cell = sid.rsplit("-", 1)[0]
        sources = GenerationRunner._parse_files(responses[sid])
        intake = IntakeValidator(entry["pattern"], entry["level"], entry["constraints_stated"]).validate(sources)
        used = [int(a["sample_id"].rsplit("-", 1)[1]) for a in excl["attempt_log"] if a["sample_id"].startswith(cell + "-")]
        used += [int(e["sample_id"].rsplit("-", 1)[1]) for e in manifest if e["sample_id"].startswith(cell + "-")]
        new_id = f"{cell}-{max(used) + 1:03d}"
        old_files = sorted(samples[sid].sources)
        print(f"{sid}: {len(old_files)} file -> {len(sources)} files {sorted(sources)}; "
              f"intake {'conforming' if intake.conforming else intake.issues}; new id {new_id}")
        if not intake.conforming:
            return 2
        attempt = next(a["attempt"] for a in excl["attempt_log"] if a["sample_id"] == sid)
        plan.append((sid, new_id, entry, sources, attempt))
    if args.dry_run:
        print("dry run: nothing written")
        return 0

    # 3. apply
    superseded = bench.parent / "superseded"
    superseded.mkdir(exist_ok=True)
    record = {"date": time.strftime("%Y-%m-%d"), "parser_fix": "GenerationRunner._split_block",
              "reason": "response held every module in one fenced block; parser kept only the first "
                        "filename comment, freezing the program as one file with unresolved sibling imports",
              "other_samples_reparsed_identically": unchanged, "repairs": []}
    for sid, new_id, entry, sources, attempt in plan:
        new_dir = bench / new_id
        new_dir.mkdir()
        for path, src in sources.items():
            (new_dir / path).parent.mkdir(parents=True, exist_ok=True)
            (new_dir / path).write_text(src, encoding="utf-8")
        shutil.move(str(bench / sid), str(superseded / sid))
        new_entry = dict(entry, sample_id=new_id, files=sorted(sources))
        manifest[manifest.index(entry)] = new_entry
        excl["attempt_log"].append({"sample_id": new_id, "attempt": attempt, "issues": [], "outcome": "accepted",
                                    "repaired_from": sid})
        record["repairs"].append({"old_id": sid, "new_id": new_id, "attempt": attempt,
                                  "old_files": sorted(samples[sid].sources), "new_files": sorted(sources)})
    excl["repairs"] = record["repairs"]
    (bench / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (bench / "exclusions.json").write_text(json.dumps(excl, indent=2), encoding="utf-8")
    (bench / "repair.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))
    print(f"benchmark now {len(load_samples(bench))} samples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
