"""Per-attempt views of the RQ4 comparison, from results/rq4-summary.json.

Majority-of-repeats alone hides retry behaviour, so this reports, for each LLM
arm: valid per repeat, at least one of the repeats, all of the repeats, each
with an exact McNemar test against planner+fallback. Exploratory: chosen after
the majority result was seen. Writes results/rq4-repeat-analysis.json.
"""

import json
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
ARMS = ["bare", "judge", "solver_rule", "solver_edge"]


def mcnemar(x, y):
    a = sum(p and not q for p, q in zip(x, y))
    c = sum(q and not p for p, q in zip(x, y))
    return {"valid": sum(y), "planner_only": a, "arm_only": c, "p": float(binomtest(a, a + c, 0.5).pvalue) if a + c else 1.0}


def main():
    blob = json.loads((ROOT / "results" / "rq4-summary.json").read_text())
    out = {}
    for name, block in blob["sets"].items():
        rows = block["rows"]
        base = [bool(r["methods"]["planner+fallback"]["valid"]) for r in rows]
        out[name] = {"n": len(rows), "planner+fallback": sum(base), "planner": sum(bool(r["methods"]["planner"]["valid"]) for r in rows)}
        for arm in ARMS:
            reps = [[x["valid"] for x in r["methods"][arm]["repeats"]] for r in rows]
            out[name][arm] = {
                "rate": sum(map(sum, reps)) / sum(map(len, reps)),
                "per_repeat": [mcnemar(base, [v[i] for v in reps]) for i in range(len(reps[0]))],
                "any": mcnemar(base, [any(v) for v in reps]),
                "all": mcnemar(base, [all(v) for v in reps]),
            }
    (ROOT / "results" / "rq4-repeat-analysis.json").write_text(json.dumps(out, indent=1))
    for name, block in out.items():
        print(name, {k: v for k, v in block.items() if not isinstance(v, dict)})
        for arm in ARMS:
            b = block[arm]
            print(f"  {arm:12} rate {b['rate']:.3f} any {b['any']['valid']} (p={b['any']['p']:.3g}) all {b['all']['valid']} (p={b['all']['p']:.3g}) "
                  f"per-repeat {[r['valid'] for r in b['per_repeat']]} p {[round(r['p'], 4) for r in b['per_repeat']]}")


if __name__ == "__main__":
    main()
