"""Decay statistics for RQ4's second clause ($0, data on disk).

1. Wilson 95% CI per generator x level cell, before and after planner.
2. Fisher minimum detectable per-cell difference at n=30 vs 30.
3. Exact Cochran-Armitage trend test on the BEFORE row (pooled = primary;
   per-generator descriptive).  After-row trend is uninformative at ceiling.
4. Offending edges per program (solver_report lines) before repair and after
   each method, natural set.  LLM arms: all scored repeats, majority-valid rows.
Writes results/decay-stats.md.
"""
import json, math, pathlib, sys, collections, itertools, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from scipy import stats
from run_repair import _records, start_set
from repair.loop import check, solver_report
from repair.planner import plan_sample
from repair.executor import execute
RES = ROOT / "results"
out = []

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

rows = json.load(open(RES / "rq4-summary.json"))["sets"]["natural"]["rows"]
def key(sid):
    g, _, l, cond, _ = sid.split("-"); return g, int(l[1])
viol = collections.Counter(key(r["sample_id"]) for r in rows)
fixed = collections.Counter(key(r["sample_id"]) for r in rows if r["methods"]["planner"]["valid"])
N = 30
out += ["## 1. Compliance per cell with Wilson 95% intervals\n",
        "| generator | level | before k/30 | CI | after planner k/30 | CI |", "|---|---|---|---|---|---|"]
before_counts = {}
for g in ("claude", "deepseek"):
    for l in (1, 2, 3):
        b = N - viol[(g, l)]; a = b + fixed[(g, l)]; before_counts[(g, l)] = b
        out.append(f"| {g} | {l} | {b}/30 | [{wilson(b,N)[0]:.3f}, {wilson(b,N)[1]:.3f}] | {a}/30 | [{wilson(a,N)[0]:.3f}, {wilson(a,N)[1]:.3f}] |")

# 2. Fisher detection limit: smallest k such that 30/30 vs (30-k)/30 has p<0.05
for k in range(1, 30):
    p = stats.fisher_exact([[30, 0], [30 - k, k]])[1]
    if p < 0.05:
        out += [f"\n## 2. Detection limit\n\nFisher exact, 30 vs 30: a cell of 30/30 differs significantly from one of {30-k}/30 (p={p:.3f}), not from {31-k}/30 (p={stats.fisher_exact([[30,0],[31-k,k-1]])[1]:.3f}). Per-cell differences below {k} programs are undetectable.\n"]
        break

# 3. Exact Cochran-Armitage trend (permutation of level labels) on BEFORE row
def ca_exact(k, n, iters=20000, seed=0):
    import numpy as np
    rng = np.random.default_rng(seed)
    scores = np.array([1, 2, 3]); labels = np.repeat(scores, n)
    y = np.concatenate([np.r_[np.ones(ki), np.zeros(ni - ki)] for ki, ni in zip(k, n)])
    stat = lambda lab: abs(np.corrcoef(lab, y)[0, 1])
    s0 = stat(labels); cnt = sum(stat(rng.permutation(labels)) >= s0 - 1e-12 for _ in range(iters))
    return (cnt + 1) / (iters + 1)
out += ["## 3. Trend across levels (before repair, non-compliant programs)\n",
        "| series | L1 | L2 | L3 | exact trend p |", "|---|---|---|---|---|"]
for name, ks, ns in [("pooled (primary)", [viol[("claude", l)] + viol[("deepseek", l)] for l in (1, 2, 3)], [60] * 3),
                     ("claude", [viol[("claude", l)] for l in (1, 2, 3)], [30] * 3),
                     ("deepseek", [viol[("deepseek", l)] for l in (1, 2, 3)], [30] * 3)]:
    out.append(f"| {name} | {ks[0]}/{ns[0]} | {ks[1]}/{ns[1]} | {ks[2]}/{ns[2]} | {ca_exact(ks, ns):.3f} |")
out.append("\nAfter the planner, non-compliance is 0/60, 1/60, 1/60: at the ceiling a trend test is uninformative and is not reported.\n")

# 4. Offending edges per program
def n_edges(sources, pattern, level):
    st = check(sources, pattern, level)
    if not st.parsed: return None
    return sum(1 for ln in solver_report(st, pattern, True).splitlines() if "offending" in ln)
samples = {s.sample_id: s for s in start_set("natural")}
episodes = collections.defaultdict(list)
for r in _records("repair-natural.jsonl"):
    if r.get("kind") == "repair_episode": episodes[(r["sample_id"], r["arm"])].append(r)
arms = ["bare", "judge", "solver_rule", "solver_edge"]
per = collections.defaultdict(lambda: collections.defaultdict(list))  # level -> method -> list
for sid, s in samples.items():
    l = s.level
    per[l]["before"].append(n_edges(s.sources, s.pattern, l))
    p, _ = plan_sample(s); r = execute(s.sources, p, s.pattern, l)
    per[l]["planner"].append(n_edges(r.sources, s.pattern, l))
    for a in arms:
        for e in episodes.get((sid, a), []):
            if e["repeat"] > 2: continue
            last = [x for x in e["rounds"] if x["parsed"]]
            final = last[-1]["sources"] if last else s.sources
            per[l][a].append(n_edges(final, s.pattern, l))
out += ["## 4. Offending edges per violating program (natural set)\n",
        "Mean (max) offending import/class edges reported by the solver. Before = original; planner = after execution (unexecuted plan keeps the original); LLM arms = final sources of every scored episode (3 repeats).\n",
        "| level | n | before | planner | bare | judge | solver_rule | solver_edge |", "|---|---|---|---|---|---|---|---|"]
def fmt(v):
    v = [x for x in v if x is not None]
    return f"{sum(v)/len(v):.2f} ({max(v)})" if v else "-"
for l in (1, 2, 3):
    out.append(f"| {l} | {len(per[l]['before'])} | " + " | ".join(fmt(per[l][m]) for m in ["before", "planner"] + arms) + " |")
allv = lambda m: [x for l in (1, 2, 3) for x in per[l][m]]
out.append(f"| all | {len(allv('before'))} | " + " | ".join(fmt(allv(m)) for m in ["before", "planner"] + arms) + " |")
(RES / "decay-stats.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
