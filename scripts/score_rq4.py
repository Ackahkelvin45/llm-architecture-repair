"""Score every RQ4 method under ONE definition of valid repair.

    .venv/bin/python scripts/score_rq4.py            # -> results/rq4-summary.{json,md}

Methods: planner, planner+fallback, greedy-first/best/worst, and the four
LLM-feedback arms. Valid repair = checker valid + labeller agrees + every
preservation guard (classes, methods, properties, stubs, root/role
laundering, imports). Deterministic methods are recomputed here ($0);
greedy best/worst costs come from results/planner-eval-*.json; LLM arms
come from results/raw/repair-<set>.jsonl; fallback from repair-fallback.jsonl.
"""

from __future__ import annotations

import difflib
import argparse
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from scipy import stats  # noqa: E402

from repair.executor import execute  # noqa: E402
from repair.greedy import greedy_repair  # noqa: E402
from repair.loop import ARMS, check, inventory, preservation  # noqa: E402
from repair.oracle import differential_run  # noqa: E402
from repair.planner import plan_sample  # noqa: E402
from run_repair import B3_RESULTS, RESULTS, _records, start_set  # noqa: E402

RES = ROOT / "results"
B3_RES = ROOT / "b3" / "results"  # b3 reads and writes only under b3/ (pre-registration §8)
SETS = {"natural": "repair-natural", "seeded-v2": "repair-seeded-v2", "seeded-v3-multi": "repair-multi", "seeded-v3-multi-renamed": "repair-multi-renamed"}
DET = ["planner", "planner+fallback", "greedy-first"]
METHODS = DET + ["greedy-best", "greedy-worst"] + list(ARMS)


def footprint(before: dict, after: dict) -> dict:
    lines, touched = 0, 0
    for f in set(before) | set(after):
        a, b = before.get(f, "").splitlines(), after.get(f, "").splitlines()
        if a != b:
            touched += 1
            lines += sum(1 for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---"))
    return {"lines": lines, "modules": touched, "new_modules": len(set(after) - set(before))}


def common_valid(sample, sources) -> bool:
    st = check(sources, sample.pattern, sample.level)
    return bool(st.parsed and st.z3_valid and st.labeller_valid
                and all(preservation(inventory(sample.sources, sample.pattern), inventory(sources, sample.pattern)).values()))


def oracle(sample, sources) -> str:
    o = differential_run(sample.sources, sources)
    return "same" if o["same"] is True else "differs" if o["same"] is False else "n/a"


def score_set(name: str, fallback: dict, evals: dict) -> list[dict]:
    rows = []
    episodes = defaultdict(list)
    for r in _records(f"{SETS[name]}.jsonl", B3_RESULTS if name == "b3" else RESULTS):
        if r.get("kind") == "repair_episode":
            episodes[(r["sample_id"], r["arm"])].append(r)
    # score only COMPLETE repeats, so every instance x arm has the same count
    # (the natural run died at a provider 402 part-way through repeat 3)
    samples = start_set(name)
    complete = 0
    present = [a for a in ARMS if any(k[1] == a for k in episodes)]
    while all(any(e["repeat"] == complete for e in episodes.get((s.sample_id, a), [])) for s in samples for a in present):
        complete += 1
    print(f"{name}: scoring {complete} complete repeat(s)")
    for s in samples:
        row = {"sample_id": s.sample_id, "pattern": s.pattern, "level": s.level, "methods": {}, "repeats_scored": complete}
        ev = evals.get(s.sample_id, {})
        row["seed"] = ev.get("seed")
        p, _ = plan_sample(s)
        r = execute(s.sources, p, s.pattern, s.level)
        v = common_valid(s, r.sources)
        row["methods"]["planner"] = {"valid": v, "rounds": 1, "llm_calls": 0, "cost_usd": 0.0, "plan_cost": p.cost,
                                     "footprint": footprint(s.sources, r.sources), "new_violations": 0,
                                     "oracle": oracle(s, r.sources) if v else "n/a", "fidelity": r.fidelity}
        fb = fallback.get(s.sample_id)
        if fb and not v:  # the fallback only counts where the planner's own execution failed
            src = fb["sources"]
            vf = common_valid(s, src)
            row["methods"]["planner+fallback"] = {"valid": vf, "rounds": 1, "llm_calls": len(fb["calls"]),
                                                  "cost_usd": sum(c["call"]["token_usage"]["input"] * 0.3e-6 + c["call"]["token_usage"]["output"] * 1.2e-6 for c in fb["calls"]),
                                                  "plan_cost": p.cost, "footprint": footprint(s.sources, src), "new_violations": 0,
                                                  "oracle": oracle(s, src) if vf else "n/a", "fidelity": vf}
        else:
            row["methods"]["planner+fallback"] = dict(row["methods"]["planner"])
        g = greedy_repair(s.sources, s.pattern, s.level)
        vg = common_valid(s, g["sources"])
        row["methods"]["greedy-first"] = {"valid": vg, "rounds": g["iterations"], "llm_calls": 0, "cost_usd": 0.0, "plan_cost": g["cost"],
                                          "footprint": footprint(s.sources, g["sources"]), "new_violations": len(g["new_violations"]),
                                          "oracle": oracle(s, g["sources"]) if vg else "n/a"}
        go = ev.get("greedy_orders", {})
        for k in ("best", "worst"):
            row["methods"][f"greedy-{k}"] = {"valid": go.get(f"{k}_valid"), "plan_cost": go.get(k), "llm_calls": 0, "cost_usd": 0.0}
        for arm in ARMS:
            reps = sorted((e for e in episodes.get((s.sample_id, arm), []) if e["repeat"] < complete), key=lambda e: e["repeat"])
            per = []
            for e in reps:
                last = [x for x in e["rounds"] if x["parsed"]]
                final = last[-1]["sources"] if last else s.sources
                cost = sum((x["repair_call"]["token_usage"]["input"] * 0.3e-6 + x["repair_call"]["token_usage"]["output"] * 1.2e-6)
                           + ((x["judge_call"]["token_usage"]["input"] * 0.2e-6 + x["judge_call"]["token_usage"]["output"] * 1.2e-6) if x.get("judge_call") else 0)
                           for x in e["rounds"])
                # re-scored here under the common definition (guards may have changed since the run)
                stf = check(final, s.pattern, s.level)
                kept = preservation(inventory(s.sources, s.pattern), inventory(final, s.pattern)) if stf.parsed else {}
                valid = bool(stf.parsed and stf.z3_valid and stf.labeller_valid and all(kept.values()))
                launder = [k for k, ok in kept.items() if not ok] if stf.z3_valid else []
                per.append({"valid": valid, "rounds": e["rounds_used"], "llm_calls": sum(1 + bool(x.get("judge_call")) for x in e["rounds"]),
                            "cost_usd": cost, "footprint": footprint(s.sources, final), "new_violations": sum(bool(x["new_violations"]) for x in e["rounds"]),
                            "oracle": oracle(s, final) if valid else "n/a", "launder": launder, "z3_valid": stf.z3_valid})
            if per:
                # majority over repeats; an even split counts as not repaired
                row["methods"][arm] = {"repeats": per, "valid": sum(x["valid"] for x in per) * 2 > len(per),
                                       "valid_mean": statistics.mean(x["valid"] for x in per)}
        rows.append(row)
        print(f"{name} {s.sample_id:<60} " + " ".join(f"{m[:8]}={int(bool(row['methods'].get(m, {}).get('valid')))}" for m in ["planner", "greedy-first", *ARMS]))
    return rows


def holm(pvals: dict) -> dict:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    out, m, running = {}, len(items), 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, p * (m - i)))
        out[k] = running
    return out


def mcnemar(a: list[bool], b: list[bool]) -> dict:
    n01 = sum(1 for x, y in zip(a, b) if x and not y)
    n10 = sum(1 for x, y in zip(a, b) if y and not x)
    p = stats.binomtest(n01, n01 + n10, 0.5).pvalue if n01 + n10 else 1.0
    return {"a_only": n01, "b_only": n10, "p": p}


def a12(x: list[float], y: list[float]) -> float:
    gt = sum(1 for i in x for j in y if i > j)
    eq = sum(1 for i in x for j in y if i == j)
    return (gt + 0.5 * eq) / (len(x) * len(y)) if x and y else float("nan")


def a12_ci(x, y, n=2000, seed=0):
    rnd = random.Random(seed)
    vals = sorted(a12(rnd.choices(x, k=len(x)), rnd.choices(y, k=len(y))) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def cochran_q(cols: list[list[bool]]) -> dict:
    k, n = len(cols), len(cols[0])
    row_sums = [sum(c[i] for c in cols) for i in range(n)]
    col_sums = [sum(c) for c in cols]
    T = sum(row_sums)
    denom = k * T - sum(r * r for r in row_sums)
    if denom == 0:
        return {"Q": 0.0, "p": 1.0}
    Q = (k - 1) * (k * sum(c * c for c in col_sums) - T * T) / denom
    return {"Q": Q, "p": float(stats.chi2.sf(Q, k - 1))}


def aggregate(rows: list[dict]) -> dict:
    agg = {}
    for m in METHODS:
        got = [r["methods"][m] for r in rows if m in r["methods"]]
        if not got:
            continue
        a = {"n": len(got), "valid": sum(bool(x.get("valid")) for x in got)}
        if m in ARMS:
            reps = [x for g in got for x in g["repeats"]]
            a.update(valid_mean=round(statistics.mean(x["valid"] for x in reps), 3), episodes=len(reps),
                     mean_rounds=round(statistics.mean(x["rounds"] for x in reps), 2),
                     cost_usd=round(sum(x["cost_usd"] for x in reps), 3),
                     new_violation_rounds=sum(x["new_violations"] for x in reps),
                     oracle=dict(Counter(x["oracle"] for x in reps)),
                     laundering=dict(Counter(k for x in reps for k in x["launder"])),
                     laundering_episodes=sum(bool(x["launder"]) for x in reps),
                     footprint_lines_median=statistics.median([x["footprint"]["lines"] for x in reps if x["valid"]] or [0]),
                     footprint_modules_median=statistics.median([x["footprint"]["modules"] for x in reps if x["valid"]] or [0]))
        elif m in DET:
            a.update(mean_rounds=round(statistics.mean(x["rounds"] for x in got), 2), cost_usd=round(sum(x["cost_usd"] for x in got), 3),
                     llm_calls=sum(x["llm_calls"] for x in got), new_violations=sum(x["new_violations"] for x in got),
                     oracle=dict(Counter(x["oracle"] for x in got)), plan_cost_median=statistics.median([x["plan_cost"] for x in got if x["plan_cost"] is not None] or [0]),
                     footprint_lines_median=statistics.median([x["footprint"]["lines"] for x in got if x["valid"]] or [0]),
                     footprint_modules_median=statistics.median([x["footprint"]["modules"] for x in got if x["valid"]] or [0]))
        else:
            a.update(plan_cost_median=statistics.median([x["plan_cost"] for x in got if x["plan_cost"] is not None] or [0]))
        agg[m] = a
    return agg


def statistics_block(rows: list[dict]) -> dict:
    pv, mc = {}, {}
    pl = [bool(r["methods"]["planner+fallback"]["valid"]) for r in rows]
    for arm in ARMS:
        if all(arm in r["methods"] for r in rows):
            res = mcnemar(pl, [bool(r["methods"][arm]["valid"]) for r in rows])
            mc[arm], pv[arm] = res, res["p"]
    h = holm(pv)
    for arm in mc:
        mc[arm]["p_holm"] = h[arm]
    out = {"mcnemar_planner_vs_arm": mc}
    cols = [pl] + [[bool(r["methods"][a]["valid"]) for r in rows] for a in ARMS if all(a in r["methods"] for r in rows)]
    if len(cols) > 2:
        out["cochran_q"] = cochran_q(cols)
    eff = {}
    for arm in ARMS:
        pairs = [(r["methods"]["planner+fallback"]["footprint"]["lines"], statistics.median(x["footprint"]["lines"] for x in r["methods"][arm]["repeats"]))
                 for r in rows if arm in r["methods"] and r["methods"]["planner+fallback"]["valid"] and r["methods"][arm]["valid"]]
        if len(pairs) >= 6:
            x, y = [p for p, _ in pairs], [q for _, q in pairs]
            w = stats.wilcoxon(x, y, zero_method="pratt") if any(a != b for a, b in pairs) else None
            eff[arm] = {"n": len(pairs), "planner_median": statistics.median(x), "arm_median": statistics.median(y),
                        "wilcoxon_p": float(w.pvalue) if w else 1.0, "A12_planner_vs_arm": a12(x, y), "A12_ci": a12_ci(x, y)}
    out["edit_footprint_lines"] = eff
    return out


def infeasible_block() -> dict:
    eps = [r for r in _records("repair-infeasible.jsonl") if r.get("kind") == "repair_episode"]
    out = {"episodes": len(eps), "by_arm": {}}
    for arm in ARMS:
        es = [e for e in eps if e["arm"] == arm]
        if es:
            out["by_arm"][arm] = {"n": len(es), "z3_valid": sum(e["z3_valid"] for e in es), "valid_repair": sum(e["valid_repair"] for e in es),
                                  "guards_failed": dict(Counter(k for e in es if e["z3_valid"] for k, ok in e["preservation"].items() if not ok)),
                                  "mean_rounds": round(statistics.mean(e["rounds_used"] for e in es), 2)}
    return out


def by_group(rows: list[dict], key) -> dict:
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return {str(k): {m: f"{a['valid']}/{a['n']}" for m, a in aggregate(v).items()} for k, v in sorted(groups.items())}


def md_table(summary: dict) -> str:
    lines = ["# RQ4 summary (common valid-repair definition)\n"]
    for name, blk in summary["sets"].items():
        lines += [f"## {name} (n={blk['n']}, LLM repeats scored={blk['repeats_scored']})\n", "| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |", "|---|---|---|---|---|---|---|---|---|---|"]
        for m, a in blk["aggregate"].items():
            o = a.get("oracle", {})
            lines.append(f"| {m} | {a['valid']}/{a['n']} | {a.get('valid_mean', '')} | {a.get('mean_rounds', '')} | {a.get('cost_usd', 0)} | {a.get('footprint_lines_median', '')} | {a.get('footprint_modules_median', '')} | {a.get('new_violations', a.get('new_violation_rounds', ''))} | {o.get('same', 0)}/{o.get('differs', 0)}/{o.get('n/a', 0)} | {a.get('laundering_episodes', '')} |")
        st = blk["statistics"]
        lines.append("\nMcNemar planner+fallback vs arm (Holm): " + ", ".join(f"{k}: p={v['p']:.3g} (holm {v['p_holm']:.3g}; planner-only {v['a_only']}, arm-only {v['b_only']})" for k, v in st["mcnemar_planner_vs_arm"].items()))
        if "cochran_q" in st:
            lines.append(f"Cochran's Q = {st['cochran_q']['Q']:.2f}, p = {st['cochran_q']['p']:.3g}")
        for k, v in st["edit_footprint_lines"].items():
            lines.append(f"- footprint lines vs {k}: n={v['n']}, medians {v['planner_median']} vs {v['arm_median']}, Wilcoxon p={v['wilcoxon_p']:.3g}, A12={v['A12_planner_vs_arm']:.2f} CI {tuple(round(c, 2) for c in v['A12_ci'])}")
        lines.append("")
    inf = summary.get("infeasible", {"by_arm": {}})
    if inf["by_arm"]:
        lines += ["## infeasible mutants (LLM arms, 1 repeat)\n", "| arm | n | checker said valid | valid repair | guards failed | mean rounds |", "|---|---|---|---|---|---|"]
    for arm, a in inf["by_arm"].items():
        lines.append(f"| {arm} | {a['n']} | {a['z3_valid']} | {a['valid_repair']} | {a['guards_failed']} | {a['mean_rounds']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    # second-repairer scoring: score_rq4.py --run natural=repair-natural-haiku --out rq4-summary-haiku
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", nargs="*", default=[], help="set=run-id overrides")
    ap.add_argument("--out", default="rq4-summary")
    args = ap.parse_args()
    for kv in args.run:
        k, v = kv.split("=")
        SETS[k] = v
    for k in [k for k in SETS if args.run and k not in {kv.split("=")[0] for kv in args.run}]:
        del SETS[k]
    fallback = {r["sample_id"]: r for r in _records("repair-fallback.jsonl") if r.get("kind") == "fallback_episode"}
    summary = {"sets": {}, "fallback": {"programs": len(fallback), "accepted_ops": sum(len(r["accepted"]) for r in fallback.values()),
                                        "failed_ops": sum(len(r["failed_ops"]) for r in fallback.values()),
                                        "valid_repairs": sum(r["valid_repair"] for r in fallback.values())}}
    for name in SETS:
        evals = {r["sample_id"]: r for r in json.loads(((B3_RES if name == "b3" else RES) / f"planner-eval-{name}.json").read_text())}
        rows = score_set(name, fallback, evals)
        blk = {"n": len(rows), "repeats_scored": rows[0]["repeats_scored"] if rows else 0,
               "aggregate": aggregate(rows), "statistics": statistics_block(rows)}
        if name in ("natural", "b3"):
            blk["by_pattern_level"] = by_group(rows, lambda r: (r["pattern"], r["level"]))
        else:
            blk["by_operator_shape"] = by_group(rows, lambda r: (r["seed"]["operator"], r["seed"].get("shape")))
        blk["rows"] = rows
        summary["sets"][name] = blk
    if "b3" not in SETS:  # thesis-only table; keep it out of the B3 summary
        summary["infeasible"] = infeasible_block()
    out = B3_RES if "b3" in SETS else RES
    (out / f"{args.out}.json").write_text(json.dumps(summary, indent=1, default=str))
    (out / f"{args.out}.md").write_text(md_table(summary))
    print(md_table(summary))


if __name__ == "__main__":
    main()
