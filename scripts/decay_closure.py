"""Compliance per generator x level, before and after repair (RQ4 second half).

Before = programs with no composition-root-aware violation (the 58 RQ4
instances are the violating ones).  After = before + instances each method
repaired validly.  Denominator: the 30 benchmark programs per generator x
level (cbo threshold 9 rows only).
"""
import json, collections, pathlib
RES = pathlib.Path(__file__).resolve().parents[1] / "results"
base = json.load(open(RES / "raw/run-20260913-015029-results.json"))
ids = {r["sample_id"] for r in base if r["cbo_threshold"] == 9}
rows = json.load(open(RES / "rq4-summary.json"))["sets"]["natural"]["rows"]
methods = ["planner", "bare", "judge", "solver_rule", "solver_edge"]

def key(sid):
    g, _, l, cond, _ = sid.split("-")
    return g, int(l[1]), cond

tot = collections.Counter(key(s) for s in ids)
viol = collections.Counter(key(r["sample_id"]) for r in rows)
fixed = {m: collections.Counter(key(r["sample_id"]) for r in rows if r["methods"][m]["valid"]) for m in methods}

def table(cells, label):
    print(f"\n### {label}\n")
    print("| generator | level | n | violating | before | " + " | ".join(f"after {m}" for m in methods) + " |")
    print("|---|---|---|---|---|" + "---|" * len(methods))
    for g, l in cells:
        ks = [k for k in tot if (k[0], k[1]) == (g, l)]
        n = sum(tot[k] for k in ks); v = sum(viol[k] for k in ks)
        aft = [f"{(n - v + sum(fixed[m][k] for k in ks)) / n:.3f}" for m in methods]
        print(f"| {g} | {l} | {n} | {v} | {(n - v) / n:.3f} | " + " | ".join(aft) + " |")

cells = [(g, l) for g in ("claude", "deepseek") for l in (1, 2, 3)]
table(cells, "All programs (stated + omitted)")
for cond in ("stated", "omitted"):
    print(f"\n### {cond} rules only\n")
    print("| generator | level | n | violating | before | " + " | ".join(f"after {m}" for m in methods) + " |")
    print("|---|---|---|---|---|" + "---|" * len(methods))
    for g, l in cells:
        k = (g, l, cond); n = tot[k]; v = viol[k]
        aft = [f"{(n - v + fixed[m][k]) / n:.3f}" for m in methods]
        print(f"| {g} | {l} | {n} | {v} | {(n - v) / n:.3f} | " + " | ".join(aft) + " |")
unrep = [(m, [r["sample_id"] for r in rows if not r["methods"][m]["valid"]]) for m in methods]
print("\nUnrepaired:"); [print(" ", m, len(u), u if len(u) < 4 else "") for m, u in unrep]
