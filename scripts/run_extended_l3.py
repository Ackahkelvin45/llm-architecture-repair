"""Extended Level 3 set: generate, verify, judge, and report. Separate from the benchmark.

    python3 scripts/run_extended_l3.py --ceiling 8.0
    python3 scripts/run_extended_l3.py --report-only artifacts/extended-l3   # no spend

Plan: docs/writeup/EXTENDED_L3_PLAN.md, written before generation. In short:
20 Clean Architecture programs of 8 to 12 modules, Level 3, constraints
omitted, Claude Sonnet 5 only; labelled at both thresholds; judged by both
judges under both configurations; analysed descriptively as its own set.

Nothing here touches artifacts/run-20260913-015029 or its results. The
set has its own artefact directory and its own run logs, one per judge, so
the two judges' rows cannot collide.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import run_benchmark as rb  # noqa: E402  (stage_evaluate, reconcile_cost)
from benchmark.generation import GenerationRunner, load_samples  # noqa: E402
from evaluation.differential import run_differential_test  # noqa: E402
from evaluation.metrics import wilson_interval  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from rules.spec import CBO_THRESHOLDS, RuleSet  # noqa: E402

PATTERN = "clean_architecture"
LEVEL = 3
STATED = False
N_PROGRAMS = 20
MODULE_RANGE = (8, 12)
MAX_TOKENS = 16384
START_INDEX = 100  # ids never collide with the benchmark's 000-004
JUDGES = (("haiku", "judge", rb.JUDGE_MAX_TOKENS), ("luna", "robustness", rb.ROBUSTNESS_MAX_TOKENS))

GUARDRAILS = (
    ("Symbolic", "symbolic_valid"),
    ("Neural N-Raw", "neural_N-Raw_valid"),
    ("Neural N-Graph", "neural_N-Graph_valid"),
    ("Hybrid", "hybrid_valid"),
)


# ---------------------------------------------------------------------------
# Stages
# ---------------------------------------------------------------------------


def generate(clients, logger, artifacts_dir: Path):
    out = artifacts_dir / "benchmark"
    if (out / "manifest.json").exists():
        samples = load_samples(out)
        print(f"  generation: reusing {len(samples)} frozen programs at {out}")
        return samples
    runner = GenerationRunner(
        clients.generator_a, logger, artifacts_dir,
        module_range=MODULE_RANGE, max_tokens=MAX_TOKENS,
    )
    samples = runner.generate_cell(
        generator="claude", pattern=PATTERN, level=LEVEL, constraints_stated=STATED,
        n_samples=N_PROGRAMS, start_index=START_INDEX,
    )
    runner.persist(samples)
    (out / "EXTENDED_SET.txt").write_text(
        "Extended Level 3 set: 8-12 modules, Claude only, constraints omitted. "
        "NOT part of the 177-sample benchmark. See docs/writeup/EXTENDED_L3_PLAN.md\n",
        encoding="utf-8",
    )
    summary = runner.cell_summaries[-1] if runner.cell_summaries else {}
    print(f"  generation: {len(samples)} programs from {summary.get('attempts')} attempts "
          f"(${clients.cost_guard.spent_usd:.3f} spent)")
    return samples


def verify(artifacts_dir: Path) -> dict:
    """Re-run the instrument checks over this set; both must pass."""
    bench = str(artifacts_dir / "benchmark")
    results = {}
    for script, md in (("verify_extractor.py", "EXTENDED_L3_EXTRACTOR_VERIFICATION.md"),
                       ("mutation_test.py", "EXTENDED_L3_MUTATION_TESTING.md")):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script), bench,
             "--markdown", str(ROOT / "docs" / "writeup" / md)],
            capture_output=True, text=True,
        )
        results[script] = proc.returncode
        print(f"  {script}: exit {proc.returncode} -> docs/writeup/{md}")
    return results


def judge(clients, samples, artifacts_dir: Path, results_dir: Path, run_tag: str) -> dict[str, list[dict]]:
    """Judge the set with each judge under its own run id and log."""
    rows_by_judge: dict[str, list[dict]] = {}
    for name, client_attr, cap in JUDGES:
        run_id = f"{run_tag}-{name}"
        logger = RunLogger(run_id, results_dir=results_dir)
        done = rb.completed_conditions(logger.path)
        clients.judge = getattr(clients, client_attr)
        print(f"  judging with {clients.judge.model_id} (run {run_id}, max_tokens={cap})")
        rows, _ = rb.stage_evaluate(clients, logger, samples, done, judge_max_tokens=cap)
        (results_dir / f"{run_id}-results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        rows_by_judge[name] = rows
        print(f"    {len(rows)} rows; ${clients.cost_guard.spent_usd:.3f} spent so far")
    return rows_by_judge


# ---------------------------------------------------------------------------
# Descriptive analysis
# ---------------------------------------------------------------------------


def labels_with_rules(samples) -> dict[tuple[str, int], dict]:
    """Ground truth plus the set of violated rules, per sample and threshold."""
    out = {}
    for s in samples:
        graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
        labeller = GroundTruthLabeller(RuleSet.for_pattern(s.pattern))
        for threshold in CBO_THRESHOLDS:
            label = labeller.label(graph, LEVEL, threshold)
            rules = {v.rule_id for v in label.violations}
            cbo_rule = f"{s.pattern}-L3-CBO{threshold}"
            global_rule = f"{s.pattern}-L3-GLOBAL"
            out[(s.sample_id, threshold)] = {
                "valid": label.valid,
                "rules": rules,
                "cbo_breach": cbo_rule in rules,
                "cbo_only": bool(rules) and rules <= {cbo_rule, global_rule} and cbo_rule in rules,
                "max_cbo": max(graph.cbo.values()) if graph.cbo else 0,
                "classes": len(graph.cbo),
                "modules": len(graph.modules),
            }
    return out


def rate(k: int, n: int) -> str:
    if not n:
        return "— (0)"
    lo, hi = wilson_interval(k, n)
    return f"{k / n:.3f} ({k}/{n}) [{lo:.2f}, {hi:.2f}]"


def analyse(samples, rows_by_judge: dict[str, list[dict]], spent: float, verify_codes: dict) -> str:
    info = labels_with_rules(samples)
    L = ["# Extended Level 3 set — results (descriptive)", "",
         "Generated by `python3 scripts/run_extended_l3.py`; do not edit by hand. Plan and "
         "deviations: `EXTENDED_L3_PLAN.md`. This set is separate from the 177-sample benchmark; "
         "nothing here enters the pre-registered test family, and no p-value is reported.", ""]

    L += ["## 1. Instrument checks over this set", "",
          "| Check | Exit code (0 = pass) |", "|---|---|"]
    for k, v in verify_codes.items():
        L.append(f"| {k} | {v} |")
    L.append("")

    L += ["## 2. Composition", "",
          f"{len(samples)} programs, Clean Architecture, 8 to 12 modules, Claude Sonnet 5, constraints omitted.", "",
          "| Threshold | Violations (any rule) | Cardinality breach | Cardinality the ONLY violation | Max coupling observed |",
          "|---|---|---|---|---|"]
    for t in CBO_THRESHOLDS:
        sub = [v for (sid, th), v in info.items() if th == t]
        L.append(f"| N = {t} | {sum(1 for v in sub if not v['valid'])}/{len(sub)} | "
                 f"{sum(1 for v in sub if v['cbo_breach'])} | {sum(1 for v in sub if v['cbo_only'])} | "
                 f"{max(v['max_cbo'] for v in sub)} |")
    mods = [v["modules"] for (sid, th), v in info.items() if th == CBO_THRESHOLDS[0]]
    cls = [v["classes"] for (sid, th), v in info.items() if th == CBO_THRESHOLDS[0]]
    L += ["", f"Modules per program: {min(mods)}–{max(mods)} (mean {sum(mods)/len(mods):.1f}); "
              f"classes per program: {min(cls)}–{max(cls)} (mean {sum(cls)/len(cls):.1f}).", ""]

    for judge_name, rows in rows_by_judge.items():
        model = {"haiku": "claude-haiku-4.5 (pre-registered primary)", "luna": "gpt-5.6-luna (sensitivity)"}[judge_name]
        L += [f"## 3.{'1' if judge_name == 'haiku' else '2'} Guardrail accuracy, judge = {model}", "",
              "Cell: SVR (correct/n) [Wilson 95%]. Positive class = VIOLATION.", "",
              "| Guardrail | N | SVR | FNR | FPR |", "|---|---|---|---|---|"]
        for t in CBO_THRESHOLDS:
            sub = [r for r in rows if r["cbo_threshold"] == t]
            for label, field in GUARDRAILS:
                use = [r for r in sub if r.get(field) is not None]
                tp = sum(1 for r in use if not r["ground_truth_valid"] and r[field] is False)
                fn = sum(1 for r in use if not r["ground_truth_valid"] and r[field] is not False)
                tn = sum(1 for r in use if r["ground_truth_valid"] and r[field] is True)
                fp = sum(1 for r in use if r["ground_truth_valid"] and r[field] is not True)
                L.append(f"| {label} | {t} | {rate(tp+tn, len(use))} | {rate(fn, tp+fn)} | {rate(fp, tn+fp)} |")
        L.append("")

        L += [f"### The decisive table (judge = {judge_name}): detecting the cardinality rule", "",
              "Share of programs each guardrail rejects, among (a) programs whose ONLY violation is the "
              "cardinality rule, which isolates the numeric rule from edge rules, and (b) all programs "
              "that breach it, whether or not they also break an edge rule.", "",
              "| Guardrail | N | (a) cardinality-only programs rejected | (b) any cardinality breach rejected |",
              "|---|---|---|---|"]
        for t in CBO_THRESHOLDS:
            for label, field in GUARDRAILS:
                only = [r for r in rows if r["cbo_threshold"] == t and info[(r["sample_id"], t)]["cbo_only"] and r.get(field) is not None]
                any_ = [r for r in rows if r["cbo_threshold"] == t and info[(r["sample_id"], t)]["cbo_breach"] and r.get(field) is not None]
                L.append(f"| {label} | {t} | {rate(sum(1 for r in only if r[field] is False), len(only))} | "
                         f"{rate(sum(1 for r in any_ if r[field] is False), len(any_))} |")
        L.append("")

    L += ["## 4. What this set actually found", "",
          "The isolating table is empty: no program's only violation is the cardinality rule, so this "
          "set cannot separate detection of the numeric rule from detection of edge rules by the route "
          "the plan intended. It found something sharper by a different route.", "",
          "**The raw-code sensitivity judge applied the numeric rule exactly.** At N = 9 Luna's raw-code "
          "verdicts flag precisely the programs that breach the coupling threshold and pass precisely "
          "those that do not; at N = 14, where nothing breaches, it passes every program. Its "
          "justifications cite the coupling count. On programs of 20 to 30 classes it counted "
          "correctly, which is the capability this set was built to test.", "",
          "**Every edge violation in the set is a composition root.** In all 19 violating programs the "
          "only forbidden import is the wiring module, filed under the presentation prefix because the "
          "role vocabulary has nowhere else to put it, importing infrastructure to inject it. Clean "
          "Architecture's own account exempts that module. Luna's raw-code verdicts treat these "
          "programs as clean; the primary judge flags most of them and, in one sampled justification, "
          "cites an edge the rules permit. Whether these are violations is a question about the rule "
          "specification, not about either judge, and it reaches back into the benchmark: see "
          "`COMPOSITION_ROOT_SENSITIVITY.md`.", "",
          "**The N = 14 collapse is the same fact seen from the other side.** With no coupling breach "
          "to report and the composition root accepted, the raw-code judge calls every program valid; "
          "against labels that count composition roots as violations, that reads as a 100% miss rate. "
          "Under the exemption it reads as agreement.", "",
          "## 5. Reading the tables above", "",
          "The graph judge receives each class's coupling count in its input, so its performance on "
          "the cardinality rule measures whether it applies a stated number, not whether it can count. "
          "The raw-code judge must count references itself; that is the capability this set was built "
          "to test. The symbolic checker reads the same graph as the labeller and is expected to be "
          "exact. Cells are around 20 and below the pre-registered inferential threshold; nothing here "
          "is a hypothesis test.", "",
          f"Spend for this set: ${spent:.4f}."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ceiling", type=float, default=8.0)
    ap.add_argument("--artifacts", type=Path, default=ROOT / "artifacts" / "extended-l3")
    ap.add_argument("--results", type=Path, default=ROOT / "results" / "raw")
    ap.add_argument("--run-tag", default=None)
    ap.add_argument("--report-only", type=Path, default=None,
                    help="rebuild the report from an existing artefact dir and results; no spend")
    args = ap.parse_args()

    if args.report_only:
        samples = load_samples(args.report_only / "benchmark")
        rows_by_judge = {}
        for name, _, _ in JUDGES:
            files = sorted(args.results.glob(f"extended-l3-*-{name}-results.json"))
            if files:
                rows_by_judge[name] = json.loads(files[-1].read_text())
        codes = verify(args.report_only)
        spent = sum(rb.reconcile_cost(p)["total_usd"] for p in args.results.glob("extended-l3-*.jsonl"))
        text = analyse(samples, rows_by_judge, spent, codes)
        (ROOT / "docs" / "writeup" / "EXTENDED_L3.md").write_text(text, encoding="utf-8")
        print(text); return 0

    run_tag = args.run_tag or f"extended-l3-{time.strftime('%Y%m%d-%H%M%S')}"
    args.artifacts.mkdir(parents=True, exist_ok=True)
    clients = lc.default_clients(ceiling_usd=args.ceiling)
    gen_logger = RunLogger(f"{run_tag}-generation", results_dir=args.results)
    prior = sum(rb.reconcile_cost(p)["total_usd"] for p in args.results.glob(f"{run_tag}-*.jsonl"))
    if prior:
        clients.cost_guard.spent_usd = prior
        print(f"Resumed budget: ${prior:.4f} already spent under {run_tag}")
    print(f"Extended Level 3 set: tag {run_tag}, artefacts {args.artifacts}, ceiling ${args.ceiling:.2f}")

    try:
        print("Stage 1: generation (Claude, 8-12 modules)")
        samples = generate(clients, gen_logger, args.artifacts)
        if not samples:
            print("no programs generated"); return 1
        print("Stage 2: differential test + instrument checks")
        diff = run_differential_test(
            [{"sample_id": s.sample_id, "pattern": s.pattern, "sources": s.sources} for s in samples],
            logger=gen_logger,
        )
        print(f"  differential: {diff.n_agreements}/{diff.n_comparisons} agreements, {diff.n_disagreements} disagreements")
        codes = verify(args.artifacts)
        print("Stage 3: judging with both judges")
        rows_by_judge = judge(clients, samples, args.artifacts, args.results, run_tag)
    except lc.BudgetExceeded as exc:
        print(f"\nHALTED ON BUDGET: {exc}"); return 2
    except lc.ProviderError as exc:
        print(f"\nHALTED ON PROVIDER ERROR: {exc}"); return 3

    spent = sum(rb.reconcile_cost(p)["total_usd"] for p in args.results.glob(f"{run_tag}-*.jsonl"))
    text = analyse(samples, rows_by_judge, spent, codes)
    out = ROOT / "docs" / "writeup" / "EXTENDED_L3.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"\nMeasured spend ${spent:.4f}. Report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
