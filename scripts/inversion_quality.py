"""Inversion-quality table over the natural set ($0).

Per INVERT: did the client class use any member of the dependency it was
decoupled from (annotation-only otherwise)?  Protocol size.  Martin
instability I = Ce/(Ca+Ce) of the source module before/after.  Offending
cross-layer edges from the source module before/after.
Writes results/inversion-quality.md.
"""
import sys, pathlib, collections, statistics
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from run_repair import start_set
from repair import executor
from repair.loop import check
from repair.planner import plan_sample

def instability(graph, mod):
    ce = sum(1 for a, b in graph.edges if a == mod); ca = sum(1 for a, b in graph.edges if b == mod)
    return ce / (ca + ce) if ca + ce else None

rows = []; used_any = 0; n_inv = 0; sizes = []; di = []
for s in start_set("natural"):
    p, _ = plan_sample(s)
    if p.status != "sat" or not p.inverts: continue
    executor.INVERT_STATS.clear()
    r = executor.execute(s.sources, p, s.pattern, s.level)
    if not r.valid: continue
    g0 = check(s.sources, s.pattern, s.level).graph; g1 = check(r.sources, s.pattern, s.level).graph
    for inv, (used, pub) in zip(p.inverts, executor.INVERT_STATS):
        n_inv += 1; used_any += used > 0; sizes.append(pub if used == 0 else used)
        smod = inv[0][0]  # inverts are ((s_mod, C), (t_mod, D))
        i0, i1 = instability(g0, smod), instability(g1, smod)
        if i0 is not None and i1 is not None: di.append(i1 - i0)
        rows.append((s.sample_id, smod, used, pub, i0, i1))
out = ["# Inversion quality (natural set, planner repairs that executed validly)\n",
       f"Inversions measured: {n_inv}. Client uses >=1 member of the decoupled class: {used_any} ({used_any/n_inv:.0%}). "
       f"Annotation-only (client never calls the dependency; Protocol mirrors its public surface): {n_inv-used_any} ({(n_inv-used_any)/n_inv:.0%}).\n",
       f"Protocol members: median {statistics.median(sizes)}, max {max(sizes)}.\n",
       f"Source-module instability I=Ce/(Ca+Ce): mean change {statistics.mean(di):+.3f} over {len(di)} modules (negative = fewer outgoing dependencies).\n",
       "| sample | source module | members used | D public methods | I before | I after |", "|---|---|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} | {e if e is None else f'{e:.2f}'} | {f if f is None else f'{f:.2f}'} |" for a, b, c, d, e, f in rows]
(ROOT / "results/inversion-quality.md").write_text("\n".join(out) + "\n"); print("\n".join(out[:6]))
