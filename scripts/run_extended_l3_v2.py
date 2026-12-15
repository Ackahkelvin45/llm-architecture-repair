"""Extended Level 3 set, phase 2: four new cells across architectures and conditions.

    /usr/local/bin/python3 scripts/run_extended_l3_v2.py --ceiling 4.80
    /usr/local/bin/python3 scripts/run_extended_l3_v2.py --report-only     # no spend

Plan: docs/writeup/EXTENDED_L3_PLAN_2.md (written before generation). New
programs are frozen under artifacts/extended-l3-v2/benchmark and judged
under run ids extended-l3v2-<tag>-{haiku,luna}. The report
(EXTENDED_L3_V2.md) covers the whole extended set: the first phase's 20
Clean Architecture omitted programs (verdicts reused from their logs) plus
the new cells. Nothing here touches the 180-sample benchmark.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import run_benchmark as rb  # noqa: E402
from benchmark.generation import GenerationRunner, load_samples  # noqa: E402
from evaluation.metrics import wilson_interval  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from rules.spec import CBO_THRESHOLDS, PATTERN_NAMES, RuleSet  # noqa: E402
from evaluation.differential import run_differential_test  # noqa: E402
import re  # noqa: E402

CELLS = (  # (pattern, constraints_stated), in generation order
    ("clean_architecture", True),
    ("hexagonal", False),
    ("mvc", False),
    ("hexagonal", True),
)
N_PER_CELL = 5
MAX_ATTEMPTS = 10
LEVEL = 3
MODULE_RANGE = (8, 12)
MAX_TOKENS = 16384
START_INDEX = 200  # phase-1 ids used 100-127
PHASE1_ART = ROOT / "artifacts" / "extended-l3"
PHASE2_ART = ROOT / "artifacts" / "extended-l3-v2"
RESULTS = ROOT / "results" / "raw"
JUDGES = (("haiku", "judge", rb.JUDGE_MAX_TOKENS), ("luna", "robustness", rb.ROBUSTNESS_MAX_TOKENS))
GUARDRAILS = (("Symbolic Guardrail", "symbolic_valid"), ("N-Raw", "neural_N-Raw_valid"),
              ("N-Graph", "neural_N-Graph_valid"), ("Hybrid Guardrail", "hybrid_valid"))
WIRING = re.compile(r"wiring|composition|main|bootstrap|container|factory|root|cli$", re.I)


def cell_name(pattern: str, stated: bool) -> str:
    return f"{PATTERN_NAMES[pattern]}, rules {'stated' if stated else 'omitted'}"


def rate(k: int, n: int) -> str:
    if not n:
        return "— (0)"
    lo, hi = wilson_interval(k, n)
    return f"{k / n:.3f} ({k}/{n}) [{lo:.2f}, {hi:.2f}]"


# ---------------------------------------------------------------------------


def generate(clients, logger) -> list:
    out = PHASE2_ART / "benchmark"
    existing = load_samples(out) if (out / "manifest.json").exists() else []
    have = defaultdict(list)
    for s in existing:
        have[(s.pattern, s.constraints_stated)].append(s)
    runner = GenerationRunner(clients.generator_a, logger, PHASE2_ART, module_range=MODULE_RANGE, max_tokens=MAX_TOKENS)
    if (out / "exclusions.json").exists():
        prior = json.loads((out / "exclusions.json").read_text())
        runner.exclusions, runner.attempt_log, runner.cell_summaries = prior["exclusions"], prior["attempt_log"], prior["cell_summaries"]
    done_cells = {c["cell"] for c in runner.cell_summaries}
    for pattern, stated in CELLS:
        key = (pattern, stated)
        tag = f"claude-{pattern}-L{LEVEL}-{'stated' if stated else 'omitted'}"
        if tag in done_cells:
            print(f"  {cell_name(pattern, stated)}: {len(have[key])} frozen (cell already attempted); skipping")
            continue
        try:
            clients.cost_guard.check_soft_limit()
        except lc.BudgetSoftLimit as exc:
            print(f"  generation stopped before {cell_name(pattern, stated)}: {exc}")
            break
        fresh = runner.generate_cell(generator="claude", pattern=pattern, level=LEVEL, constraints_stated=stated,
                                     n_samples=N_PER_CELL, start_index=START_INDEX, max_attempts=MAX_ATTEMPTS)
        have[key].extend(fresh)
        all_samples = [s for k in have for s in have[k]]
        runner.persist(all_samples)
        summ = runner.cell_summaries[-1]
        print(f"  {cell_name(pattern, stated)}: {len(fresh)}/{N_PER_CELL} from {summ['attempts']} attempts "
              f"(${clients.cost_guard.spent_usd:.3f} spent)")
    samples = [s for k in have for s in have[k]]
    (out / "EXTENDED_SET.txt").write_text("Extended Level 3 set, phase 2. NOT part of the 180-sample benchmark. "
                                          "See docs/writeup/EXTENDED_L3_PLAN_2.md\n")
    return samples


def verify() -> dict:
    codes = {}
    bench = str(PHASE2_ART / "benchmark")
    for script, md in (("verify_extractor.py", "EXTENDED_L3_V2_EXTRACTOR_VERIFICATION.md"),
                       ("mutation_test.py", "EXTENDED_L3_V2_MUTATION_TESTING.md")):
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / script), bench, "--markdown",
                               str(ROOT / "docs" / "writeup" / md)], capture_output=True, text=True)
        codes[script] = proc.returncode
        print(f"  {script}: exit {proc.returncode}")
    return codes


def judge(clients, samples, run_tag: str) -> dict[str, list[dict]]:
    rows_by_judge = {}
    for name, attr, cap in JUDGES:
        run_id = f"{run_tag}-{name}"
        logger = RunLogger(run_id, results_dir=RESULTS)
        done = rb.completed_conditions(logger.path)
        clients.judge = getattr(clients, attr)
        print(f"  judging with {clients.judge.model_id} (run {run_id})")
        rows, _ = rb.stage_evaluate(clients, logger, samples, done, judge_max_tokens=cap)
        (RESULTS / f"{run_id}-results.json").write_text(json.dumps(rows, indent=2))
        rows_by_judge[name] = rows
        print(f"    {len(rows)} rows; ${clients.cost_guard.spent_usd:.3f} spent so far")
    return rows_by_judge


# ---------------------------------------------------------------------------


def label_info(samples) -> dict:
    info = {}
    for s in samples:
        g = ASTDependencyExtractor(s.pattern).extract(s.sources)
        rs = RuleSet.for_pattern(s.pattern)
        lab = GroundTruthLabeller(rs)
        for t in CBO_THRESHOLDS:
            L = lab.label(g, LEVEL, t)
            rules = {v.rule_id for v in L.violations if "GLOBAL" not in v.rule_id}
            cbo = any("CBO" in r for r in rules)
            edges = [(a, b) for a, b in g.edges if any(g.module_role(a) == sr and g.module_role(b) == tr for sr, tr in rs.forbidden_edges)]
            wiring_only = bool(edges) and all(WIRING.search(a.split(".")[-1]) for a, _ in edges) and not any("-L2-" in r or "CBO" in r for r in rules)
            info[(s.sample_id, t)] = {"valid": L.valid, "cbo": cbo, "cbo_only": cbo and rules == {r for r in rules if "CBO" in r},
                                     "wiring_only": (not L.valid) and wiring_only, "max_cbo": max(g.cbo.values()) if g.cbo else 0,
                                     "cell": (s.pattern, s.constraints_stated), "modules": len(g.modules), "classes": len(g.cbo)}
    return info


def report(samples, rows_by_judge, spent: float, codes: dict, attempts: dict) -> str:
    info = label_info(samples)
    cells = [("clean_architecture", False)] + list(CELLS)
    L = ["# Extended Level 3 set, phases 1 and 2 — results (descriptive)", "",
         "Generated by `python3 scripts/run_extended_l3_v2.py`; do not edit by hand. Plans: `EXTENDED_L3_PLAN.md` (phase 1, "
         "Clean Architecture omitted, 20 programs) and `EXTENDED_L3_PLAN_2.md` (phase 2, four further cells of five). Claude Sonnet 5 "
         "only, 8–12 modules, Level 3. Separate from the 180-sample benchmark; descriptive; no p-value.", ""]
    L += ["## 1. Instrument checks over the phase-2 programs", "", "| Check | Exit code (0 = pass) |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in codes.items()] + [""]

    L += ["## 2. Composition by cell (Level 3 at N = 9)", "",
          "| Cell | Programs | Attempts | Violations | Coupling breaches | Coupling the only violation | Wiring-module-only violations | Highest coupling |",
          "|---|---|---|---|---|---|---|---|"]
    for pattern, stated in cells:
        sub = [v for (sid, t), v in info.items() if t == 9 and v["cell"] == (pattern, stated)]
        if not sub:
            L.append(f"| {cell_name(pattern, stated)} | 0 | {attempts.get((pattern, stated), '—')} | — | — | — | — | — |"); continue
        L.append(f"| {cell_name(pattern, stated)} | {len(sub)} | {attempts.get((pattern, stated), '—')} | {sum(not v['valid'] for v in sub)} | "
                 f"{sum(v['cbo'] for v in sub)} | {sum(v['cbo_only'] for v in sub)} | {sum(v['wiring_only'] for v in sub)} | {max(v['max_cbo'] for v in sub)} |")
    L.append("")
    L += ["At N = 14 the coupling breaches are:", "", "| Cell | Coupling breaches at N = 14 |", "|---|---|"]
    for pattern, stated in cells:
        sub = [v for (sid, t), v in info.items() if t == 14 and v["cell"] == (pattern, stated)]
        L.append(f"| {cell_name(pattern, stated)} | {sum(v['cbo'] for v in sub)} of {len(sub)} |")
    L.append("")

    L += ["## 3. Generator compliance with the coupling limit (stated against omitted)", "",
          "| Architecture | Coupling breaches, rules omitted | Coupling breaches, rules stated |", "|---|---|---|"]
    for pattern in ("clean_architecture", "hexagonal", "mvc"):
        row = []
        for stated in (False, True):
            sub = [v for (sid, t), v in info.items() if t == 9 and v["cell"] == (pattern, stated)]
            row.append(rate(sum(v["cbo"] for v in sub), len(sub)) if sub else "not generated")
        L.append(f"| {PATTERN_NAMES[pattern]} | {row[0]} | {row[1]} |")
    L.append("")

    for jname, rows in rows_by_judge.items():
        by_id = {(r["sample_id"], r["cbo_threshold"]): r for r in rows}
        L += [f"## 4.{'1' if jname == 'haiku' else '2'} Guardrail accuracy, judge = {'Claude Haiku 4.5 (primary)' if jname == 'haiku' else 'gpt-5.6-luna (second)'}", "",
              "Pooled over every program in the set with a verdict from this judge. SVR (correct/n) [Wilson 95%]; positive class = VIOLATION.", "",
              "| Guardrail | N | SVR | FNR | FPR | Coupling breaches rejected | Coupling-only programs rejected |", "|---|---|---|---|---|---|---|"]
        for t in CBO_THRESHOLDS:
            for label, field in GUARDRAILS:
                use = [(k, v) for k, v in info.items() if k[1] == t and k in by_id and by_id[k].get(field) is not None]
                tp = sum(1 for k, v in use if not v["valid"] and by_id[k][field] is False)
                fn = sum(1 for k, v in use if not v["valid"] and by_id[k][field] is not False)
                tn = sum(1 for k, v in use if v["valid"] and by_id[k][field] is True)
                fp = sum(1 for k, v in use if v["valid"] and by_id[k][field] is not True)
                br = [(k, v) for k, v in use if v["cbo"]]; only = [(k, v) for k, v in use if v["cbo_only"]]
                L.append(f"| {label} | {t} | {rate(tp + tn, len(use))} | {rate(fn, tp + fn)} | {rate(fp, tn + fp)} | "
                         f"{rate(sum(1 for k, v in br if by_id[k][field] is False), len(br))} | {rate(sum(1 for k, v in only if by_id[k][field] is False), len(only))} |")
        L.append("")
        L += [f"Per cell, N = 9, judge = {jname}: programs each guardrail got right.", "",
              "| Cell | n | " + " | ".join(g for g, _ in GUARDRAILS) + " |", "|---|---|" + "---|" * len(GUARDRAILS)]
        for pattern, stated in cells:
            keys = [k for k, v in info.items() if k[1] == 9 and v["cell"] == (pattern, stated) and k in by_id]
            if not keys:
                continue
            cellrow = []
            for _, field in GUARDRAILS:
                ok = sum(1 for k in keys if by_id[k].get(field) is not None and by_id[k][field] == info[k]["valid"])
                cellrow.append(f"{ok}/{len(keys)}")
            L.append(f"| {cell_name(pattern, stated)} | {len(keys)} | " + " | ".join(cellrow) + " |")
        L.append("")
    L += ["## 5. Reading this", "",
          "Cells hold five programs (twenty in the phase-1 cell), below any inferential threshold; every figure is a count. The set "
          "differs from the benchmark in size and generator by design and is never pooled with it. Deviations from the plan, if any, "
          "are listed in the runbook.", "", f"Spend for phase 2: ${spent:.4f}."]
    return "\n".join(L) + "\n"


def load_phase1_rows() -> dict[str, list[dict]]:
    out = {}
    for name, _, _ in JUDGES:
        files = sorted(RESULTS.glob(f"extended-l3-2026*-{name}-results.json"))
        if files:
            out[name] = json.loads(files[-1].read_text())
    return out


def attempts_by_cell() -> dict:
    att = {}
    for art in (PHASE1_ART, PHASE2_ART):
        f = art / "benchmark" / "exclusions.json"
        if f.exists():
            for c in json.loads(f.read_text())["cell_summaries"]:
                m = re.match(r"claude-(.+)-L3-(stated|omitted)", c["cell"])
                if m:
                    att[(m.group(1), m.group(2) == "stated")] = c["attempts"]
    return att


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ceiling", type=float, default=4.80)
    ap.add_argument("--run-tag", default=None)
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    phase1 = load_samples(PHASE1_ART / "benchmark")
    if args.report_only:
        phase2 = load_samples(PHASE2_ART / "benchmark") if (PHASE2_ART / "benchmark" / "manifest.json").exists() else []
        rows = load_phase1_rows()
        for name, _, _ in JUDGES:
            files = sorted(RESULTS.glob(f"extended-l3v2-*-{name}-results.json"))
            if files:
                rows.setdefault(name, []); rows[name] = rows[name] + json.loads(files[-1].read_text())
        codes = verify() if phase2 else {}
        spent = sum(rb.reconcile_cost(p)["total_usd"] for p in RESULTS.glob("extended-l3v2-*.jsonl"))
        text = report(phase1 + phase2, rows, spent, codes, attempts_by_cell())
        (ROOT / "docs" / "writeup" / "EXTENDED_L3_V2.md").write_text(text); print(text); return 0

    run_tag = args.run_tag or f"extended-l3v2-{time.strftime('%Y%m%d-%H%M%S')}"
    PHASE2_ART.mkdir(parents=True, exist_ok=True)
    clients = lc.default_clients(ceiling_usd=args.ceiling)
    gen_logger = RunLogger(f"{run_tag}-generation", results_dir=RESULTS)
    prior = sum(rb.reconcile_cost(p)["total_usd"] for p in RESULTS.glob(f"{run_tag}-*.jsonl"))
    if prior:
        clients.cost_guard.spent_usd = prior
    print(f"Extended set phase 2: tag {run_tag}, ceiling ${args.ceiling:.2f}")
    codes, rows = {}, {}
    try:
        print("Stage 1: generation")
        phase2 = generate(clients, gen_logger)
        if not phase2:
            print("no programs generated"); return 1
        print("Stage 2: differential + instrument checks")
        diff = run_differential_test([{"sample_id": s.sample_id, "pattern": s.pattern, "sources": s.sources} for s in phase2], logger=gen_logger)
        print(f"  differential: {diff.n_agreements}/{diff.n_comparisons}")
        codes = verify()
        print("Stage 3: judging")
        rows = judge(clients, phase2, run_tag)
    except lc.BudgetExceeded as exc:
        print(f"\nHALTED ON BUDGET: {exc}")
    except lc.ProviderError as exc:
        print(f"\nHALTED ON PROVIDER ERROR: {exc}")
    phase2 = load_samples(PHASE2_ART / "benchmark") if (PHASE2_ART / "benchmark" / "manifest.json").exists() else []
    allrows = load_phase1_rows()
    for name in rows:
        allrows[name] = allrows.get(name, []) + rows[name]
    spent = sum(rb.reconcile_cost(p)["total_usd"] for p in RESULTS.glob(f"{run_tag}-*.jsonl"))
    text = report(phase1 + phase2, allrows, spent, codes, attempts_by_cell())
    out = ROOT / "docs" / "writeup" / "EXTENDED_L3_V2.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"\nSpend ${spent:.4f}. Report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
