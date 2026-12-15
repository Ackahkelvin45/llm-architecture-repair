"""Live demo: run the three guardrails on a few benchmark programs and compare
with the ground truth, in front of an audience.

    .venv/bin/python scripts/demo_guardrails.py                 # symbolic + labeller only ($0)
    .venv/bin/python scripts/demo_guardrails.py --live          # adds N-Raw, N-Graph, Hybrid (Haiku, a few cents)
    .venv/bin/python scripts/demo_guardrails.py --ids <id> ...  # choose programs

Default programs: two clean, three violating (one Level 1 edge, one Level 2
conditional, one Hexagonal ports→core). Uses the frozen benchmark read-only
and the same guardrail classes as the thesis run. Logs to results/raw/demo-guardrails.jsonl.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from neural.guardrail import NeuralGuardrail  # noqa: E402
from neural.hybrid import HybridGuardrail  # noqa: E402
from rules.spec import PATTERN_NAMES, RuleSet  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
import demo_style as st  # noqa: E402
from symbolic.z3_guardrail import SymbolicGuardrail  # noqa: E402

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
DEFAULT_IDS = [
    "claude-mvc-L2-omitted-000",                  # clean, 4 modules
    "claude-clean_architecture-L3-stated-001",    # clean, Level 3
    "deepseek-clean_architecture-L2-omitted-000", # L1: presentation -> infrastructure
    "claude-mvc-L2-stated-005",                   # L2: authenticated view -> controller
    "claude-hexagonal-L1-omitted-001",            # L1: ports -> core
]
def short(k: int, s) -> str:
    return f"{k}. {s.pattern.replace('clean_architecture', 'clean-arch')} L{s.level}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", default=DEFAULT_IDS)
    ap.add_argument("--live", action="store_true", help="call the Haiku judge for N-Raw, N-Graph and Hybrid stage 2")
    ap.add_argument("--ceiling", type=float, default=0.50)
    args = ap.parse_args()

    samples = {s.sample_id: s for s in load_samples(BENCH)}
    logger = RunLogger("demo-guardrails", ROOT / "results" / "raw")
    judge = None
    if args.live:
        guard = lc.CostGuard(args.ceiling)
        judge = lc.OpenRouterClient(lc.HAIKU, cost_guard=guard)
    st.banner("DETECTION · do these programs follow their architecture?",
              "Z3 (symbolic) vs an LLM judge (Claude Haiku, 3 votes) vs the hybrid" if judge else
              "Z3 (symbolic) against the ground truth · add --live for the LLM judge")
    table = []
    for k, sid in enumerate(args.ids, 1):
        s = samples[sid]
        rules = RuleSet.for_pattern(s.pattern)
        graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
        st.section(f"Program {k} of {len(args.ids)}", sid)
        print(f"  {PATTERN_NAMES[s.pattern]} · Level {s.level} · rules {'stated in' if s.constraints_stated else 'omitted from'} the prompt · {len(s.sources)} files")
        edges = sorted(graph.edges)
        for i, (a, b) in enumerate(edges):
            print(f"  {st.grey('imports' if i == 0 else '       ')}  {a} {st.grey('→')} {b}")

        truth = GroundTruthLabeller(rules).label(graph, s.level)
        t0 = time.perf_counter()
        sym = SymbolicGuardrail(rules).check(graph, s.level)
        ms = (time.perf_counter() - t0) * 1000
        print()
        st.kv("Ground truth", st.bold(st.verdict(truth.valid)))
        print("  " + st.grey("─" * (st.W - 4)))

        def line(name: str, valid: bool | None, note: str) -> bool:
            ok = valid == truth.valid
            print(f"  {st.pad(name, 22)} {st.pad(st.verdict(valid), 10)} {st.tick(ok)} {st.pad(st.green('correct') if ok else st.red('wrong'), 8)} {st.grey(note)}")
            return ok

        row = {"id": short(k, s), "truth": truth.valid, "Z3": line("Z3 (symbolic)", sym.valid, f"{ms:.0f} ms, names the rule")}
        for r in sym.violated_rules:
            print(f"  {' ' * 22} {st.red('•')} {st.rule_text(r)}")
        if judge is not None:
            code = "\n\n".join(f"# {p}\n{c}" for p, c in s.sources.items())
            for cfg, label, kw in (("N-Raw", "LLM judge · code", {"code": code}), ("N-Graph", "LLM judge · graph", {"graph": graph})):
                print(st.grey(f"  {label}: asking Claude Haiku (3 votes)…"), end="", flush=True)
                v = NeuralGuardrail(cfg, judge, logger).judge(sid, s.pattern, s.level, **kw)
                print("\r\033[K" if st.ON else "\n", end="")
                n_bad = sum(x is False for x in v.votes)
                row[cfg] = line(label, v.valid, f"{n_bad}/{len(v.votes)} votes say violation")
            print(st.grey("  Hybrid: Z3 first, then the LLM only if Z3 passes…"), end="", flush=True)
            h = HybridGuardrail(rules, judge, logger).check(sid, graph, s.sources, s.level)
            print("\r\033[K" if st.ON else "\n", end="")
            note = ("Z3 found it, LLM not needed" if not h.stage1_valid else
                    "Z3 passed, LLM reviewed the Service" if h.stage2_checked else "Z3 passed, nothing for the LLM")
            row["Hybrid"] = line("Hybrid (Z3 + LLM)", h.valid, note)
        table.append(row)

    cols = [("Z3", "Z3")] + ([("N-Raw", "LLM·code"), ("N-Graph", "LLM·graph"), ("Hybrid", "Hybrid")] if judge else [])
    st.section("Scoreboard", "who got it right?", st.magenta)
    print("  " + st.bold(st.pad("program", 18) + st.pad("truth", 11) + "".join(st.pad(h, 11) for _, h in cols)))
    for r in table:
        print("  " + st.pad(r["id"], 18) + st.pad(st.verdict(r["truth"]), 11)
              + "".join(st.pad(st.tick(r[c]), 11) for c, _ in cols))
    print("  " + st.grey("─" * (st.W - 4)))
    n = len(table)
    score = lambda c: (st.green if sum(r[c] for r in table) == n else st.red)(f"{sum(r[c] for r in table)}/{n}")
    print("  " + st.bold(st.pad("correct", 29)) + "".join(st.pad(score(c), 11) for c, _ in cols))
    if judge is not None:
        print("\n  " + st.grey(f"spent ≈ ${judge.cost_guard.spent_usd:.3f}"))
    print()


if __name__ == "__main__":
    main()
