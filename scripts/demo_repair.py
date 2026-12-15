"""Live demo: repair one violating program with the planner, then (optionally)
with an LLM feedback arm, and score both by the common valid-repair definition.

    .venv/bin/python scripts/demo_repair.py                                   # planner only ($0), natural default
    .venv/bin/python scripts/demo_repair.py --set seeded-v3-multi --id multi-000-claude-clean_architecture-L2-stated-000
    .venv/bin/python scripts/demo_repair.py --live --arm solver_edge          # adds one DeepSeek episode (~1 cent)

Planner = Z3 MaxSAT over MOVE / INVERT; executor applies the plan; guards +
differential oracle decide validity. LLM arm = the same loop as the thesis runs.
"""
from __future__ import annotations

import argparse
import webbrowser
import difflib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_repair import start_set  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from repair.executor import execute  # noqa: E402
from repair.loop import check, inventory, preservation, run_episode  # noqa: E402
from repair.oracle import differential_run  # noqa: E402
from repair.planner import plan_sample  # noqa: E402
import demo_graph_html as gh  # noqa: E402
import demo_style as ui  # noqa: E402

def changed_lines(before: dict[str, str], after: dict[str, str]) -> int:
    n = 0
    for p in sorted(set(before) | set(after)):
        a, b = before.get(p, "").splitlines(), after.get(p, "").splitlines()
        n += sum(1 for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---"))
    return n


def show_guards(kept: dict[str, bool]) -> None:
    for k, v in kept.items():
        print(f"    {ui.tick(v)} {ui.pad(ui.GUARDS.get(k, k), 46)} {ui.grey(k)}")


def output_text(oracle: dict, short: bool = False) -> str:
    return (ui.green("unchanged") if oracle.get("same") else ui.red("DIFFERENT") if oracle.get("same") is False
            else ui.grey("n/a (no demo to run)" if short else f"not comparable ({oracle.get('reason')})"))


def show_graph(args, llm: dict | None) -> None:
    """Write an interactive before / after-planner / after-LLM graph of this run and open it."""
    print(ui.grey("  drawing the graphs…"), flush=True)
    entry = gh.build(args.set, args.id)
    if llm:
        entry.update(llm)
    out = ROOT / "results" / "demo" / "last-repair.html"
    gh.write_page([entry], out)
    print(f"  {ui.cyan('graph')}  {out.relative_to(ROOT)}  {ui.grey('(Before · After planner · After LLM)')}")
    if not args.no_graph:
        webbrowser.open(out.as_uri())


def yes_no(ok: bool) -> str:
    return ui.green(ui.bold("YES")) if ok else ui.red(ui.bold("NO"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="natural", choices=["natural", "seeded-v2", "seeded-v3-multi", "seeded-v3-multi-renamed"])
    ap.add_argument("--id", default="claude-mvc-L2-stated-005")
    ap.add_argument("--live", action="store_true", help="also run one LLM feedback episode with DeepSeek")
    ap.add_argument("--arm", default="solver_edge", choices=["bare", "judge", "solver_rule", "solver_edge"])
    ap.add_argument("--ceiling", type=float, default=0.25)
    ap.add_argument("--no-graph", action="store_true", help="write the graph page but do not open the browser")
    args = ap.parse_args()

    s = next(x for x in start_set(args.set) if x.sample_id == args.id)
    status = check(s.sources, s.pattern, s.level)
    before = inventory(s.sources, s.pattern)
    ui.banner("REPAIR · fix the architecture without breaking the program",
              "the Z3 planner vs an LLM (DeepSeek) given the solver's feedback" if args.live else
              "the Z3 planner · add --live to compare with an LLM (DeepSeek)")

    # ---- the problem -------------------------------------------------------
    ui.section("1", "THE PROBLEM", ui.red)
    ui.kv("program", ui.bold(s.sample_id))
    ui.kv("size", f"{len(s.sources)} files · {len(before.classes)} classes · {len(before.methods)} public methods")
    ui.kv("rules broken", ui.red(str(len(status.violated_rules))))
    for r in sorted(status.violated_rules):
        print(f"    {ui.red('✗')} {ui.rule_text(r)}")

    # ---- planner -----------------------------------------------------------
    ui.section("2", "PLANNER · Z3 finds the cheapest legal fix", ui.blue)
    plan, (pred_ok, _) = plan_sample(s)
    print(ui.grey("  prices: MOVE a definition = 2 (+1 for a new module) · INVERT a dependency = 5"))
    if plan.status == "unsat":
        print(f"  {ui.red('No legal repair exists.')} Z3 proves it; the conflicting constraints are:")
        for c in plan.unsat_core:
            print(f"    • {c}")
        return
    ui.kv("result", f"{ui.green('found')} · {len(plan.moves) + len(plan.inverts)} operations · "
                    f"total cost {ui.bold(str(plan.cost))} · {plan.solve_seconds * 1000:.1f} ms")
    ui.kv("search size", ui.grey(f"{plan.n_bool} yes/no choices, {plan.n_clauses} constraints"))
    print()
    created = set()
    for d, src, dst in plan.moves:
        fresh = dst in plan.new_modules and dst not in created
        created.add(dst)
        print(f"    {ui.cyan('MOVE  ')} {ui.bold(d[1])}  {ui.grey(src + ' →')} {dst}" + (ui.yellow("  (creates this module)") if fresh else ""))
    for c, d in plan.inverts:
        print(f"    {ui.magenta('INVERT')} {ui.bold(c[1])} {ui.grey('stops importing')} {d[1]}")
    if plan.inverts:
        print(ui.grey("           INVERT = depend on a small interface instead; the real object is passed in"))
    print()
    ui.kv("plan checked", ui.tick(pred_ok) + " Z3 confirms the planned graph obeys every rule")

    # ---- executor ----------------------------------------------------------
    ui.section("3", "EXECUTOR · apply the plan with refactoring tools (no LLM)", ui.blue)
    ex = execute(s.sources, plan, s.pattern, s.level)
    print(f"    {ui.green('✓')} {len(ex.applied)} of {len(plan.moves) + len(plan.inverts)} operations applied")
    for op, why in ex.failed:
        print(f"    {ui.red('✗')} {op}: {why}")
    after = check(ex.sources, s.pattern, s.level)
    kept = preservation(before, inventory(ex.sources, s.pattern))
    oracle = differential_run(s.sources, ex.sources)
    plan_lines = changed_lines(s.sources, ex.sources)
    valid = after.z3_valid and after.labeller_valid and all(kept.values()) and oracle.get("same") is not False
    ui.kv("rules broken after", ui.green("0 · Z3 says clean") if after.z3_valid else ui.red(f"{len(after.violated_rules)} still broken"))
    ui.kv("program output", output_text(oracle))
    ui.kv("lines changed", str(plan_lines))
    print(f"  {ui.grey('guards · did the repair keep the program intact?')}")
    show_guards(kept)
    print("\n  " + ui.big(valid, "PLANNER: VALID REPAIR ✓", "PLANNER: NOT A VALID REPAIR ✗"))

    if not args.live:
        print()
        show_graph(args, None)
        print()
        return

    # ---- LLM arm -----------------------------------------------------------
    ui.section("4", "LLM REPAIR · DeepSeek gets the code + the solver's feedback", ui.yellow)
    guard = lc.CostGuard(args.ceiling)
    repairer = lc.OpenAICompatClient.for_deepseek(cost_guard=guard)
    judge = lc.OpenAICompatClient.for_openai(cost_guard=guard) if args.arm == "judge" else None
    print(ui.grey(f"  arm {args.arm} · asking DeepSeek to rewrite the program (up to 3 rounds)…"), flush=True)
    ep = run_episode(s, args.arm, 0, repairer, judge)
    for r in ep["rounds"]:
        res = ui.green("Z3 says clean") if r["z3_valid"] else ui.red(f"{len(r['violated_rules'])} rules still broken")
        extra = ui.red(f" · {len(r['new_violations'])} new violations") if r["new_violations"] else ""
        print(f"    round {r['round']}: {res}{extra}")
    final = [r for r in ep["rounds"] if r["parsed"]]
    final_sources = final[-1]["sources"] if final else s.sources
    inv_after = inventory(final_sources, s.pattern)
    lost = sorted(before.methods - inv_after.methods)
    lost_defs = sorted(set(before.roles) - set(inv_after.roles))
    oracle2 = differential_run(s.sources, final_sources)
    llm_lines = changed_lines(s.sources, final_sources)
    ui.kv("rules broken after", ui.green("0 · Z3 says clean") if ep["z3_valid"] else ui.red("still broken"))
    ui.kv("program output", output_text(oracle2))
    ui.kv("lines changed", str(llm_lines))
    print(f"  {ui.grey('guards · did the repair keep the program intact?')}")
    show_guards(ep["preservation"])
    if lost:
        print(f"    {ui.red('public methods deleted:')} {', '.join(lost[:6])}{' …' if len(lost) > 6 else ''}")
    if lost_defs:
        print(f"    {ui.red('definitions deleted or moved out of their layer:')} {', '.join(lost_defs[:6])}{' …' if len(lost_defs) > 6 else ''}")
    print("\n  " + ui.big(ep["valid_repair"], "LLM: VALID REPAIR ✓", "LLM: NOT A VALID REPAIR ✗"))
    if ep["z3_valid"] and not ep["valid_repair"]:
        print()
        ui.wrap("The rule checker is satisfied, but the program was damaged to get there. "
                "That is why a valid repair needs the guards, not just the checker.", 4, ui.yellow)

    # ---- side by side ------------------------------------------------------
    ui.section("5", "SIDE BY SIDE", ui.magenta)
    rows = [
        ("rules fixed", ui.tick(after.z3_valid), ui.tick(ep["z3_valid"])),
        ("program kept intact", ui.tick(all(kept.values())), ui.tick(all(ep["preservation"].values()))),
        ("program output", output_text(oracle, True), output_text(oracle2, True)),
        ("lines changed", str(plan_lines), str(llm_lines)),
        ("done by", "Z3 + refactoring tools", "LLM rewrite"),
        ("cost", f"{plan.solve_seconds * 1000:.0f} ms · $0", f"${guard.spent_usd:.3f}"),
        ("VALID REPAIR", yes_no(valid), yes_no(ep["valid_repair"])),
    ]
    print("  " + ui.bold(ui.pad("", 24) + ui.pad("Planner", 26) + "LLM"))
    for name, a, b in rows:
        print("  " + ui.pad(ui.grey(name), 24) + ui.pad(a, 26) + b)
    print()
    llm = None
    if final:
        llm = {"llm": gh.graph_json(final_sources, s.pattern, s.level), "llm_info": {"who": f"DeepSeek, {args.arm}", "valid": bool(ep["valid_repair"]), "guards": ep["preservation"],
                                      "lines": llm_lines, "rounds": len(ep["rounds"]), "cost": guard.spent_usd,
                                      "lost": lost, "lost_defs": lost_defs}}
    show_graph(args, llm)
    print()



if __name__ == "__main__":
    main()
