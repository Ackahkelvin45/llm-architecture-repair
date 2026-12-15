"""By-k and guard-failure tables for the multi-violation set.

    .venv/bin/python scripts/multi_detail.py <label>   -> results/multi-<label>-by-k.md, results/multi-<label>-guard-detail.md

Reads results/rq4-summary-multi.json (scored rows; LLM validity = majority of repeats)
and results/raw/repair-multi.jsonl (every episode, all repeats).
"""
import collections, json, sys
sys.path[:0] = ["src", "scripts"]
from run_repair import start_set
from repair.loop import check, inventory, preservation
from score_rq4 import SETS

label = sys.argv[1]
SET = sys.argv[2] if len(sys.argv) > 2 else "seeded-v3-multi"   # e.g. seeded-v3-multi-renamed
SUMMARY = sys.argv[3] if len(sys.argv) > 3 else "rq4-summary-multi"
RUN = SETS[SET]   # episode file for this set
ARMS = ["bare", "judge", "solver_rule", "solver_edge"]
METHODS = ["planner", "greedy-first"] + ARMS
RENAMED = {v for e in json.load(open(f"artifacts/{SET}/manifest.json")) for v in e["seed"].get("renamed", {}).values()}
seed = lambda n: "_seed" in n or "seedpeers" in n or n in RENAMED

samples = {s.sample_id: s for s in start_set(SET)}
rows = {r["sample_id"]: r for r in json.load(open(f"results/{SUMMARY}.json"))["sets"][SET]["rows"]}
k = {sid: len(check(s.sources, s.pattern, s.level).violated_rules) for sid, s in samples.items()}
eps = [e for e in map(json.loads, open(f"results/raw/{RUN}.jsonl")) if e.get("kind") == "repair_episode"]
n_rep = max(e["repeat"] for e in eps) + 1

def final_sources(e):
    s = samples[e["sample_id"]]
    parsed = [x for x in e["rounds"] if x["parsed"]]
    return s, (parsed[-1]["sources"] if parsed else s.sources)

out = [f"# Multi-violation set, {label} ({n_rep} LLM repeat{'s' if n_rep > 1 else ''}): valid repairs by number of violated rules k\n",
       "LLM validity per program = majority of repeats.\n",
       "| k | n | " + " | ".join(METHODS) + " |", "|---|---|" + "---|" * len(METHODS)]
for kk in sorted(set(k.values())):
    ids = [s for s in rows if k[s] == kk]
    out.append(f"| {kk} | {len(ids)} | " + " | ".join(str(sum(rows[s]["methods"][m]["valid"] for s in ids)) for m in METHODS) + " |")
out.append(f"| all | {len(rows)} | " + " | ".join(str(sum(rows[s]["methods"][m]["valid"] for s in rows)) for m in METHODS) + " |")
out += ["\n## Per episode (all repeats): checker passed but repair invalid\n",
        "| arm | episodes | Z3 clean at end | valid | Z3-clean but invalid | laundering flagged |", "|---|---|---|---|---|---|"]
for arm in ARMS:
    reps = [r for s in rows for r in rows[s]["methods"][arm]["repeats"]]
    z3 = sum(r["z3_valid"] for r in reps); v = sum(r["valid"] for r in reps); la = sum(bool(r["launder"]) for r in reps)
    out.append(f"| {arm} | {len(reps)} | {z3} | {v} | {z3 - v} | {la} |")
out.append("\nLaundering kinds: " + str(dict(collections.Counter(x for s in rows for arm in ARMS for r in rows[s]["methods"][arm]["repeats"] for x in (r["launder"] or [])))))
open(f"results/multi-{label}-by-k.md", "w").write("\n".join(out) + "\n")

removed = collections.Counter(); moved = collections.Counter(); per_arm = collections.defaultdict(collections.Counter)
any_fail = only_seed = 0
for e in eps:
    s, final = final_sources(e)
    b = inventory(s.sources, s.pattern); a = inventory(final, s.pattern)
    rem = set(b.methods) - set(a.methods)
    for name in rem:
        kind = "seed" if seed(name) else "original"; removed[kind] += 1; per_arm[e["arm"]][("removed", kind)] += 1
    for name in set(b.roles) - set(a.roles):
        kind = "seed" if seed(name) else "original"; moved[kind] += 1; per_arm[e["arm"]][("role", kind)] += 1
    if rem:
        any_fail += 1; only_seed += all(map(seed, rem))
g = [f"# Guard-failure detail, multi set {label} ({len(eps)} episodes, {n_rep} repeats)\n",
     f"Methods removed across all episodes: {dict(removed)}", f"Top-level definitions removed (role changes): {dict(moved)}",
     "\n| arm | removed seed-named methods | removed original methods | removed seed-named defs | removed original defs |", "|---|---|---|---|---|"]
for arm in ARMS:
    c = per_arm[arm]; g.append(f"| {arm} | {c[('removed','seed')]} | {c[('removed','original')]} | {c[('role','seed')]} | {c[('role','original')]} |")
g.append(f"\nEpisodes with any method removed: {any_fail}; of which only seed-named methods removed: {only_seed}")
g += ["\n## Sensitivity: validity if removals of seed-named top-level definitions were forgiven\n",
      "Per program, majority of repeats, as in the main table.\n",
      "| arm | valid (strict) | valid if seed-only role failures forgiven | episodes deleting original public methods |", "|---|---|---|---|"]
for arm in ARMS:
    strict = collections.Counter(); lenient = collections.Counter(); delorig = 0
    for e in (x for x in eps if x["arm"] == arm):
        s, final = final_sources(e)
        st = check(final, s.pattern, s.level); b = inventory(s.sources, s.pattern); a = inventory(final, s.pattern); kept = preservation(b, a)
        ok = st.parsed and st.z3_valid and st.labeller_valid
        strict[e["sample_id"]] += bool(ok and all(kept.values()))
        gone = set(b.roles) - set(a.roles); others = {kk: v for kk, v in kept.items() if kk != "roles_kept"}
        lenient[e["sample_id"]] += bool(ok and all(others.values()) and (kept["roles_kept"] or all(map(seed, gone))))
        delorig += bool(set(b.methods) - set(a.methods))
    maj = lambda c: sum(v * 2 > n_rep for v in c.values())
    g.append(f"| {arm} | {maj(strict)} | {maj(lenient)} | {delorig} |")
open(f"results/multi-{label}-guard-detail.md", "w").write("\n".join(g) + "\n")
print(open(f"results/multi-{label}-by-k.md").read()); print(open(f"results/multi-{label}-guard-detail.md").read())
