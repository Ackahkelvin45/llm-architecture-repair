"""Build artifacts/seeded-v3-multi: several interacting violations per program ($0).

Composes the existing operators on one clean program: a live chain (k wiring
functions, L1+L2), then a forbidden class->class reference, then a coupling
overflow. Three to five rules are violated at once, so the greedy baseline's
rule order matters and the planner's one-shot optimum can be compared with
greedy under every ordering.

    .venv/bin/python scripts/build_multi.py --seed 0
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from benchmark.generation import load_samples  # noqa: E402
from build_chain_live import make_live  # noqa: E402
from repair.defgraph import modname  # noqa: E402
from repair.loop import check, imports_cleanly  # noqa: E402
from repair.seeding import inject_cbo, inject_forbidden_ref, inject_interacting  # noqa: E402

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
OUT = ROOT / "artifacts" / "seeded-v3-multi"


def compose(s, rng):
    k = rng.choice([2, 3])
    r1 = inject_interacting(s, random.Random(rng.random()), k=k)
    if isinstance(r1, str):
        return r1
    src = dict(r1.sources)
    path = next(p for p in src if modname(p) == r1.params["module"])
    src[path] = make_live(src[path], r1.params["functions"])
    s2 = dataclasses.replace(s, sources=src)
    r2 = inject_forbidden_ref(s2, random.Random(rng.random()))  # optional: skipped when no legal pair remains
    ref = None if isinstance(r2, str) else r2
    s3 = dataclasses.replace(s, sources=(ref.sources if ref else src), level=3)
    r3 = inject_cbo(s3, random.Random(rng.random()))
    if isinstance(r3, str):
        return r3
    ref_cost = ref.expected["cost_upper_bound"] if ref else 0
    bound = r1.expected["cost_upper_bound"] + ref_cost + r3.expected["cost_upper_bound"]
    return r3.sources, {"chain": r1.params, "forbidden_ref": ref.params if ref else None, "cbo": r3.params}, \
        {"feasible": r3.expected["feasible"], "cost_upper_bound": bound, "min_inverts": (ref.expected["min_inverts"] if ref else 0) + r3.expected["min_inverts"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    clean = [s for s in load_samples(BENCH) if s.level >= 2 and check(s.sources, s.pattern, s.level).z3_valid]
    OUT.mkdir(parents=True, exist_ok=True)
    manifest, skips = [], {}
    for s in clean:
        r = compose(s, rng)
        if isinstance(r, str):
            skips[s.sample_id] = r
            continue
        sources, params, expected = r
        st = check(sources, s.pattern, 3)
        if not st.parsed or st.z3_valid or not imports_cleanly(sources):
            skips[s.sample_id] = "mutant not violating or does not import"
            continue
        sid = f"multi-{len(manifest):03d}-{s.sample_id}"
        for p, code in sources.items():
            f = OUT / sid / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(code, encoding="utf-8")
        manifest.append({"sample_id": sid, "pattern": s.pattern, "level": 3, "constraints_stated": s.constraints_stated,
                         "generator": s.generator, "files": sorted(sources), "parent_id": s.sample_id,
                         "seed": {"operator": "multi", "shape": "chain+ref+cbo" if params["forbidden_ref"] else "chain+cbo", "params": params, "expected": expected,
                                  "parent_level": s.level, "violated_rules": sorted(st.violated_rules)}})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (OUT / "skips.json").write_text(json.dumps(skips, indent=1))
    print("built", len(manifest), "skipped", len(skips))
    for k, v in list(skips.items())[:5]:
        print("  skip", k, v)


if __name__ == "__main__":
    main()
