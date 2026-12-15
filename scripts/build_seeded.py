"""Build the seeded hard-instance benchmark (RQ4, $0).

    .venv/bin/python scripts/build_seeded.py --seed 0 --out artifacts/seeded-v1 --version 1
    .venv/bin/python scripts/build_seeded.py --seed 0 --out artifacts/seeded-v2 --version 2

v2 alternates two shapes for interacting (chain / fanout) and infeasible
(class->function or module-scope / same-module CBO); v1 is kept as built.

Applies the definition-level operators in src/repair/seeding.py to the
clean benchmark programs until each quota is met, writes every mutant as a
sample directory, and a manifest in the frozen-benchmark format plus a
``seed`` record (operator, params, expected feasibility / cost bound).
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from repair.loop import check, imports_cleanly  # noqa: E402
from repair.seeding import OPERATORS, SHAPES  # noqa: E402

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
QUOTAS = {"forbidden_ref": 40, "interacting": 30, "cbo": 15, "infeasible": 15}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="artifacts/seeded-v1")
    ap.add_argument("--version", type=int, default=1)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    clean = [s for s in load_samples(BENCH) if check(s.sources, s.pattern, s.level).z3_valid]
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    manifest, skips, n = [], Counter(), Counter()
    for op, quota in QUOTAS.items():
        order = clean[:]
        rng.shuffle(order)
        k_cycle = [2, 3, 4]
        i = 0
        while n[op] < quota and i < 3 * len(order):
            s = order[i % len(order)]
            i += 1
            fn = OPERATORS[op]
            if args.version >= 2 and op in SHAPES:
                fn = SHAPES[op][n[op] % len(SHAPES[op])]  # alternate shapes by quota slot
            kw = {"k": k_cycle[(i // len(order)) % 3]} if fn is OPERATORS["interacting"] else {}
            r = fn(s, random.Random(rng.random()), **kw)
            if isinstance(r, str):
                skips[(op, r)] += 1
                continue
            if not check(r.sources, s.pattern, r.level).parsed or check(r.sources, s.pattern, r.level).z3_valid:
                skips[(op, "mutant parsed but not violating")] += 1
                continue
            if not imports_cleanly(r.sources):
                skips[(op, "mutant does not import cleanly")] += 1
                continue
            sid = f"seed-{op}-{n[op]:03d}-{s.sample_id}"
            d = out / sid
            d.mkdir(exist_ok=True)
            for path, code in r.sources.items():
                (d / path).write_text(code, encoding="utf-8")
            manifest.append({"sample_id": sid, "pattern": s.pattern, "level": r.level, "constraints_stated": s.constraints_stated,
                             "generator": s.generator, "files": sorted(r.sources), "parent_id": s.sample_id,
                             "seed": {"operator": op, "shape": r.params.get("shape") or r.params.get("form") or {"interacting": "chain", "cbo": "cross_module"}.get(op, "default"),
                                      "params": {**r.params, **kw}, "expected": r.expected, "parent_level": s.level}})
            n[op] += 1
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (out / "skips.json").write_text(json.dumps([{"operator": o, "reason": r, "count": c} for (o, r), c in skips.items()], indent=1))
    print("produced:", dict(n))
    for (o, r), c in sorted(skips.items()):
        print(f"skipped {o:14s} {c:3d}  {r}")


if __name__ == "__main__":
    main()
