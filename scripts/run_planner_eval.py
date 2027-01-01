"""Planner vs greedy evaluation on the natural or seeded instances ($0).

    .venv/bin/python scripts/run_planner_eval.py --set natural
    .venv/bin/python scripts/run_planner_eval.py --set seeded

Per instance: plan (status, cost, solve time, core), verify, execute
(fidelity, validity, preservation), behaviour oracle, greedy baseline.
Writes results/planner-eval-<set>.json and prints the summary table.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from repair.executor import execute  # noqa: E402
from repair.greedy import greedy_orderings  # noqa: E402
from repair.loop import imports_cleanly, violating_samples  # noqa: E402
from repair.oracle import differential_run  # noqa: E402
from repair.planner import plan_sample  # noqa: E402

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
SEEDED = ROOT / "artifacts" / "seeded-v1"


def evaluate(sample, seed_rec=None) -> dict:
    p, (vz, vl) = plan_sample(sample)
    row = {"sample_id": sample.sample_id, "pattern": sample.pattern, "level": sample.level, "seed": seed_rec,
           "plan": {"status": p.status, "cost": p.cost, "moves": len(p.moves), "inverts": len(p.inverts),
                    "new_modules": p.new_modules, "core": p.unsat_core, "solve_s": p.solve_seconds,
                    "verify": [vz, vl]}}
    if p.status == "sat":
        r = execute(sample.sources, p, sample.pattern, sample.level)
        row["exec"] = {"applied": len(r.applied), "failed": r.failed, "fidelity": r.fidelity, "valid": r.valid,
                       "preservation": r.preservation, "imports": imports_cleanly(r.sources) if r.applied else None}
        row["oracle"] = {k: v for k, v in differential_run(sample.sources, r.sources).items() if k in ("same", "reason")} \
            if r.applied and not r.failed else {"same": None, "reason": "not fully executed"}
    g = greedy_orderings(sample.sources, sample.pattern, sample.level)
    row["greedy"] = g["first"]  # alphabetical order: the baseline as first defined
    row["greedy_orders"] = {"n": g["n_orders"], "n_tie_best": g.get("n_tie_best"), "best": g["best"]["cost"], "best_valid": g["best"]["valid"],
                            "worst": g["worst"]["cost"], "worst_valid": g["worst"]["valid"]}
    return row


def summarise(rows: list[dict], seeded: bool) -> None:
    sat = [r for r in rows if r["plan"]["status"] == "sat"]
    print(f"\ninstances {len(rows)}: sat {len(sat)}, unsat {sum(r['plan']['status'] == 'unsat' for r in rows)}, "
          f"other {sum(r['plan']['status'] not in ('sat', 'unsat') for r in rows)}")
    if seeded:
        exp_inf = [r for r in rows if r["seed"]["expected"]["feasible"] is False]
        exp_feas = [r for r in rows if r["seed"]["expected"]["feasible"]]
        print(f"expected infeasible {len(exp_inf)}: planner unsat on {sum(r['plan']['status'] == 'unsat' for r in exp_inf)}, "
              f"cores non-empty {sum(bool(r['plan']['core']) for r in exp_inf)}")
        print(f"expected feasible {len(exp_feas)}: false UNSAT {sum(r['plan']['status'] != 'sat' for r in exp_feas)}")
        gaps = [r["plan"]["cost"] - r["seed"]["expected"]["cost_upper_bound"] for r in exp_feas
                if r["plan"]["status"] == "sat" and r["seed"]["expected"]["cost_upper_bound"] is not None]
        if gaps:
            print(f"planner cost - upper bound: median {statistics.median(gaps)}, >0 in {sum(g > 0 for g in gaps)}, <0 in {sum(g < 0 for g in gaps)}")
        print("by operator:", dict(Counter(r["seed"]["operator"] for r in rows)))
    ts = [r["plan"]["solve_s"] for r in rows]
    print(f"solve time ms: median {1000*statistics.median(ts):.1f}, max {1000*max(ts):.1f}")
    ex = [r for r in sat if "exec" in r]
    print(f"executor: fidelity {sum(r['exec']['fidelity'] for r in ex)}/{len(ex)}, valid {sum(r['exec']['valid'] for r in ex)}, "
          f"fully applied {sum(not r['exec']['failed'] for r in ex)}, preservation all-true "
          f"{sum(all(r['exec']['preservation'].values()) for r in ex if r['exec']['preservation'])}")
    fails = Counter(reason for r in ex for _, reason in r["exec"]["failed"])
    if fails:
        print("  failure reasons:", dict(fails))
    orc = [r.get("oracle", {}) for r in ex]
    print(f"oracle: same {sum(o.get('same') is True for o in orc)}, differs {sum(o.get('same') is False for o in orc)}, "
          f"n/a {sum(o.get('same') is None for o in orc)} ({dict(Counter(o.get('reason') for o in orc if o.get('same') is None))})")
    gr = [r for r in rows if r["plan"]["status"] == "sat"]
    pc = [r["plan"]["cost"] for r in gr]
    gc = [r["greedy"]["cost"] for r in gr]
    print(f"greedy: valid {sum(r['greedy']['valid'] for r in gr)}/{len(gr)}, cost > planner in {sum(g > p for g, p in zip(gc, pc))}, "
          f"cost ratio median {statistics.median([g / p for g, p in zip(gc, pc) if p]) if pc else 'n/a':.2f}, "
          f"introduced new violations in {sum(bool(r['greedy']['new_violations']) for r in gr)}, "
          f"stopped early {sum(bool(r['greedy']['stopped']) for r in gr)}")
    gb = [r["greedy_orders"]["best"] for r in gr]
    gw = [r["greedy_orders"]["worst"] for r in gr]
    print(f"greedy orderings: best-order cost > planner in {sum(b > p for b, p in zip(gb, pc))}, "
          f"worst-order cost > planner in {sum(w > p for w, p in zip(gw, pc))}, "
          f"best-order ratio median {statistics.median([b / p for b, p in zip(gb, pc) if p]) if pc else 'n/a':.2f}, "
          f"worst-order ratio median {statistics.median([w / p for w, p in zip(gw, pc) if p]) if pc else 'n/a':.2f}, "
          f"orders tried median {statistics.median(r['greedy_orders']['n'] for r in gr)}")
    if seeded:
        print("by shape:", dict(Counter(r["seed"].get("shape", "n/a") for r in rows)))
        for op in ("forbidden_ref", "interacting", "cbo"):
            sub = [r for r in gr if r["seed"]["operator"] == op]
            if sub:
                print(f"  {op:14s} n={len(sub)} planner cost median {statistics.median(r['plan']['cost'] for r in sub)}, "
                      f"greedy median {statistics.median(r['greedy']['cost'] for r in sub)}, greedy>planner {sum(r['greedy']['cost'] > r['plan']['cost'] for r in sub)}, "
                      f"best-order greedy>planner {sum(r['greedy_orders']['best'] > r['plan']['cost'] for r in sub)}, "
                      f"exec fidelity {sum(r.get('exec', {}).get('fidelity', False) for r in sub)}, exec valid {sum(r.get('exec', {}).get('valid', False) for r in sub)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, help="natural | seeded (= artifacts/seeded-v1) | seeded-v2 | ...")
    ap.add_argument("--dir", help="seeded benchmark directory (default artifacts/<set>, 'seeded' -> seeded-v1)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.set in ("natural", "b3"):  # b3 = held-out replication, benchmark under b3/
        samples = violating_samples(load_samples(BENCH if args.set == "natural" else ROOT / "b3" / "artifacts" / "b3-gen" / "benchmark"))
        seeds = {}
    else:
        d = Path(args.dir) if args.dir else (SEEDED if args.set == "seeded" else ROOT / "artifacts" / args.set)
        samples = load_samples(d)
        seeds = {e["sample_id"]: e["seed"] for e in json.loads((d / "manifest.json").read_text())}
    if args.limit:
        samples = samples[: args.limit]
    rows = []
    for s in samples:
        row = evaluate(s, seeds.get(s.sample_id))
        rows.append(row)
        e = row.get("exec", {})
        print(f"{s.sample_id:60s} {row['plan']['status']:5s} cost={row['plan']['cost']} fid={e.get('fidelity')} "
              f"orc={row.get('oracle', {}).get('same')} greedy={row['greedy']['cost']}/{row['greedy']['valid']}", flush=True)
    out = Path(args.out or ROOT / "results" / f"planner-eval-{args.set}.json")
    out.write_text(json.dumps(rows, indent=1, default=str))
    summarise(rows, args.set not in ("natural", "b3"))


if __name__ == "__main__":
    main()
