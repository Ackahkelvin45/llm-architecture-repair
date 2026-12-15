"""Score the pre-registered solver_guard run (rq4-results.md §2e) under the common valid-repair definition.

    .venv/bin/python scripts/score_guard.py   # $0 -> results/multi-guard-summary.{json,md}
"""
import json, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score_rq4 import RES, check, footprint, inventory, mcnemar, oracle, preservation, start_set, _records  # noqa: E402

base = {r["sample_id"]: r["methods"] for r in json.loads((RES / "rq4-summary-multi.json").read_text())["sets"]["seeded-v3-multi"]["rows"]}
eps = defaultdict(list)
for r in _records("repair-multi-guard.jsonl"):
    if r.get("kind") == "repair_episode":
        eps[r["sample_id"]].append(r)
rows, failed, cost = [], Counter(), 0.0
for s in start_set("seeded-v3-multi"):
    per = []
    for e in sorted(eps[s.sample_id], key=lambda e: e["repeat"]):
        last = [x for x in e["rounds"] if x["parsed"]]
        final = last[-1]["sources"] if last else s.sources
        st = check(final, s.pattern, s.level)
        kept = preservation(inventory(s.sources, s.pattern), inventory(final, s.pattern)) if st.parsed else {}
        valid = bool(st.parsed and st.z3_valid and st.labeller_valid and all(kept.values()))
        if not valid:
            failed.update(["checker"] if not st.z3_valid else [k for k, ok in kept.items() if not ok])
        cost += sum(x["repair_call"]["token_usage"]["input"] * 0.3e-6 + x["repair_call"]["token_usage"]["output"] * 1.2e-6 for x in e["rounds"])
        per.append({"valid": valid, "z3": st.z3_valid, "rounds": e["rounds_used"], "lines": footprint(s.sources, final)["lines"],
                    "oracle": oracle(s, final) if valid else "n/a"})
    assert len(per) == 3, s.sample_id
    rows.append({"sample_id": s.sample_id, "k": len(eps[s.sample_id][0]["initial_violated_rules"]), "repeats": per,
                 "guard": sum(p["valid"] for p in per) >= 2, "edge": bool(base[s.sample_id]["solver_edge"]["valid"]),
                 "planner": bool(base[s.sample_id]["planner"]["valid"])})
att = [p for r in rows for p in r["repeats"]]
out = {"n": len(rows), "guard_valid": sum(r["guard"] for r in rows), "edge_valid": sum(r["edge"] for r in rows), "planner_valid": sum(r["planner"] for r in rows),
       "per_attempt_valid": sum(p["valid"] for p in att), "attempts": len(att), "checker_clean_attempts": sum(p["z3"] for p in att),
       "valid_in_all_3": sum(all(p["valid"] for p in r["repeats"]) for r in rows), "valid_in_any": sum(any(p["valid"] for p in r["repeats"]) for r in rows),
       "rounds": dict(Counter(p["rounds"] for p in att)), "mean_rounds": statistics.mean(p["rounds"] for p in att),
       "failed_reasons_in_invalid_attempts": dict(failed), "oracle_valid_attempts": dict(Counter(p["oracle"] for p in att if p["valid"])),
       "lines_median_valid": statistics.median(p["lines"] for p in att if p["valid"]),
       "by_k": {k: f"{sum(r['guard'] for r in rows if r['k']==k)}/{sum(r['k']==k for r in rows)}" for k in sorted({r['k'] for r in rows})},
       "H1_guard_vs_edge": mcnemar([r["guard"] for r in rows], [r["edge"] for r in rows]),
       "planner_vs_guard": mcnemar([r["planner"] for r in rows], [r["guard"] for r in rows]),
       "planner_only": [r["sample_id"] for r in rows if r["planner"] and not r["guard"]], "guard_only": [r["sample_id"] for r in rows if r["guard"] and not r["planner"]],
       "cost_usd": round(cost, 3), "rows": rows}
(RES / "multi-guard-summary.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
