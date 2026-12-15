"""Turn a completed run into the section 3.8 statistics and the Chapter 4 tables.

    python3 scripts/analyse_results.py results/raw/<run-id>-results.json
    python3 scripts/analyse_results.py results/raw/<run-id>-results.json \
        --markdown docs/writeup/RESULTS_TABLES.md

Everything inferential here was pre-registered in section 3.8 before the run:
Structural Validity Rate (SVR) by level with Wilson intervals, the six-test
McNemar family (Hybrid against Symbolic and against Neural at each level)
under Holm-Bonferroni, and percentile bootstrap intervals (B = 10,000) on
paired differences and on the Constraint Decay Index (CDI) under all three
definitions. Everything else is descriptive, labelled so, with exact counts.

Two points the pre-registration left open are settled openly here:
- "Hybrid versus neural" names no input configuration. N-Raw is the family's
  comparator; the N-Graph comparisons sit outside the family, and the family
  is re-corrected at every wider size to show whether any conclusion depends
  on that choice.
- Level 3 was judged at both CBO thresholds. The family tests each level once,
  at the first threshold (N = 9); N = 14 is a sensitivity analysis.

Aggregation follows section 3.6: majority over parseable votes, a 2-1 split
resolved to the majority side. The Hybrid Guardrail's stage-2 code resolved
only unanimous votes and logged a 2-1 split as None, so the Hybrid verdict is
re-aggregated here from the logged stage-2 votes; the as-logged verdict is kept
as a sensitivity analysis.

The positive class is VIOLATION throughout: FNR = missed violations / actual
violations, FPR = wrongly rejected valid samples / actual valid samples.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evaluation.metrics import (  # noqa: E402
    B_BOOTSTRAP,
    bootstrap_cdi,
    bootstrap_ci,
    bootstrap_stratified,
    cdi_diff,
    cdi_ratio,
    cdi_slope,
    confusion_counts,
    fleiss_kappa,
    fnr,
    fpr,
    holm_adjusted,
    mcnemar_exact,
    wilson_interval,
)
from neural.guardrail import NeuralGuardrail  # noqa: E402
from rules.spec import CBO_THRESHOLDS  # noqa: E402

# the pipeline's own rule, so analysis and pipeline cannot drift apart
majority = NeuralGuardrail._majority

GUARDRAILS = (
    ("Symbolic", "symbolic_valid"),
    ("Neural N-Raw", "neural_N-Raw_valid"),
    ("Neural N-Graph", "neural_N-Graph_valid"),
    ("Hybrid", "hybrid_majority"),
)
BASELINE = ("Always-VIOLATION baseline", None)
HYBRID_AS_LOGGED = ("Hybrid (as logged, None excluded)", "hybrid_valid")
COMPARATORS = GUARDRAILS[:3]
LEVELS = (1, 2, 3)
PATTERNS = ("clean_architecture", "mvc", "hexagonal")
PATTERN_LABEL = {"clean_architecture": "Clean Architecture", "mvc": "MVC", "hexagonal": "Hexagonal"}
GENERATORS = ("claude", "deepseek")
GENERATOR_LABEL = {"claude": "Claude Sonnet 5", "deepseek": "DeepSeek"}
TIE = 1e-12


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

class Doc:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def h(self, level: int, text: str) -> None:
        self.lines += ["", "#" * level + " " + text, ""]

    def p(self, text: str) -> None:
        self.lines += [text, ""]

    def table(self, headers: list[str], body: list[list]) -> None:
        self.lines.append("| " + " | ".join(headers) + " |")
        self.lines.append("|" + "|".join("---" for _ in headers) + "|")
        for row in body:
            self.lines.append("| " + " | ".join(str(c) for c in row) + " |")
        self.lines.append("")

    def text(self) -> str:
        return "\n".join(self.lines).strip() + "\n"


def rate(k: int, n: int) -> str:
    return f"{k / n:.3f} ({k}/{n})" if n else "undefined (0/0)"


def interval(lo: float, hi: float) -> str:
    return f"[{lo:.3f}, {hi:.3f}]"


def pval(p: float) -> str:
    return f"{p:.1e}" if p < 1e-4 else f"{p:.4f}"


def signed(x: float) -> str:
    return f"{x:+.3f}"


# ---------------------------------------------------------------------------
# Loading and verdicts
# ---------------------------------------------------------------------------

def reaggregate_hybrid(logged: dict) -> bool | None:
    """Section 3.6 aggregation applied to the logged Hybrid stages."""
    if not logged["stage1"]:
        return False  # structural stage rejected: stage 2 never runs
    votes = logged.get("stage2_votes") or []
    if not votes:
        return True  # no Service class: nothing for stage 2 to judge
    return majority(votes)


def load(results_path: Path, log_path: Path, threshold: int):
    rows = json.loads(results_path.read_text(encoding="utf-8"))
    records = [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    hybrid_log = {}
    for rec in records:
        if rec.get("kind") == "guardrail_call" and rec.get("guardrail") == "Hybrid":
            key = (rec["sample_id"], int(rec["cbo_threshold"]))
            if key in hybrid_log:
                raise SystemExit(f"duplicate Hybrid record for {key}")
            hybrid_log[key] = rec["verdict"]
    for row in rows:
        logged = hybrid_log[(row["sample_id"], row["cbo_threshold"])]
        row["hybrid_logged"] = logged
        row["hybrid_majority"] = reaggregate_hybrid(logged)
    primary = [r for r in rows if r["level"] < 3 or r["cbo_threshold"] == threshold]
    alternate = [r for r in rows if r["level"] == 3 and r["cbo_threshold"] != threshold]
    return rows, primary, alternate, records


def verdict(row: dict, field: str | None) -> bool | None:
    return False if field is None else row[field]


def usable(rows: list[dict], field: str | None) -> list[dict]:
    return [r for r in rows if verdict(r, field) is not None]


def outcomes(rows: list[dict], field: str | None) -> list[bool]:
    """Per-sample correctness; a None verdict is excluded, never scored."""
    return [verdict(r, field) == r["ground_truth_valid"] for r in usable(rows, field)]


def at_level(rows: list[dict], level: int) -> list[dict]:
    return [r for r in rows if r["level"] == level]


def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


# ---------------------------------------------------------------------------
# 0. Integrity
# ---------------------------------------------------------------------------

def integrity(rows, records, artifacts_dir: Path) -> tuple[list[list], bool]:
    from benchmark.generation import load_samples
    from evaluation.differential import run_differential_test
    from extractor.ast_extractor import ASTDependencyExtractor
    from labeller.ground_truth import GroundTruthLabeller
    from rules.spec import RuleSet
    from symbolic.z3_guardrail import SymbolicGuardrail

    checks: list[list] = []
    ok = True

    samples = load_samples(artifacts_dir)
    by_id = {s.sample_id: s for s in samples}
    same_ids = {r["sample_id"] for r in rows} == set(by_id)
    ok &= same_ids
    checks.append(["Frozen samples vs result rows",
                   f"{len(samples)} frozen samples, {len(rows)} rows; sample-id sets identical: "
                   f"{'yes' if same_ids else 'NO'}"])

    reproduced = 0
    for row in rows:
        s = by_id[row["sample_id"]]
        rule_set = RuleSet.for_pattern(s.pattern)
        graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
        truth = GroundTruthLabeller(rule_set).label(graph, s.level, row["cbo_threshold"]).valid
        sym = SymbolicGuardrail(rule_set).check(graph, s.level, row["cbo_threshold"]).valid
        reproduced += truth == row["ground_truth_valid"] and sym == row["symbolic_valid"]
    ok &= reproduced == len(rows)
    checks.append(["Ground truth and Symbolic verdict re-derived offline from frozen sources",
                   f"{reproduced}/{len(rows)} rows reproduced"])

    report = run_differential_test(
        [{"sample_id": s.sample_id, "pattern": s.pattern, "sources": s.sources} for s in samples]
    )
    ok &= not report.disagreements
    checks.append(["Differential test (labeller vs Symbolic) re-run offline",
                   f"{report.n_agreements}/{report.n_comparisons} agreements, "
                   f"{len(report.disagreements)} disagreements"])

    log_votes = defaultdict(list)
    for rec in records:
        if rec.get("kind") == "api_call" and rec.get("batch_id") in ("neural-N-Raw", "neural-N-Graph"):
            log_votes[(rec["batch_id"][len("neural-"):], rec["sample_id"])].append(
                (rec["timestamp"], rec["parsed_verdict"]))
    vote_match = maj_match = maj_total = 0
    for config in ("N-Raw", "N-Graph"):
        for sid in by_id:
            sample_rows = sorted((r for r in rows if r["sample_id"] == sid),
                                 key=lambda r: r["cbo_threshold"])
            from_log = [v for _, v in sorted(log_votes[(config, sid)])]
            vote_match += from_log == sum((r[f"neural_{config}_votes"] for r in sample_rows), [])
            for r in sample_rows:
                maj_total += 1
                maj_match += majority(r[f"neural_{config}_votes"]) == r[f"neural_{config}_valid"]
    ok &= vote_match == 2 * len(by_id) and maj_match == maj_total
    checks.append(["Neural per-vote verdicts: JSONL vs results file (ordered)",
                   f"{vote_match}/{2 * len(by_id)} sample x configuration vote sequences identical"])
    checks.append(["Section 3.6 majority rule reproduces logged neural verdicts",
                   f"{maj_match}/{maj_total}"])

    hybrid_same = sum(r["hybrid_majority"] == r["hybrid_valid"] for r in rows)
    changed = [r for r in rows if r["hybrid_majority"] != r["hybrid_valid"]]
    checks.append(["Section 3.6 majority rule reproduces logged Hybrid verdicts",
                   f"{hybrid_same}/{len(rows)}; the exception"
                   + ("s" if len(changed) != 1 else "")
                   + ": " + "; ".join(
                       f"{r['sample_id']} (N={r['cbo_threshold']}), stage-2 votes "
                       f"{r['hybrid_logged']['stage2_votes']} logged None, majority "
                       f"{r['hybrid_majority']}" for r in changed)])

    api = [r for r in records if r.get("kind") == "api_call"]
    stops = sum(r.get("finish_reason") == "stop" for r in api)
    checks.append(["API calls ending with finish_reason = stop (no truncation)",
                   f"{stops}/{len(api)}"])
    anthropic = [r for r in api if str(r.get("model_string", "")).startswith("anthropic/")]
    routed = sum((r.get("request_params") or {}).get("routing") == "Anthropic" for r in anthropic)
    checks.append(["Anthropic-model calls served by Anthropic via OpenRouter (pinned, no fallback)",
                   f"{routed}/{len(anthropic)}"])

    l3 = defaultdict(dict)
    for r in rows:
        if r["level"] == 3:
            l3[r["sample_id"]][r["cbo_threshold"]] = r
    stable = sum(
        all(d[CBO_THRESHOLDS[0]][f] == d[CBO_THRESHOLDS[1]][f]
            for f in ("ground_truth_valid", "symbolic_valid", "hybrid_majority"))
        for d in l3.values()
    )
    checks.append(["L3 samples whose ground truth, Symbolic and Hybrid verdicts are identical "
                   f"at N = {CBO_THRESHOLDS[0]} and N = {CBO_THRESHOLDS[1]}",
                   f"{stable}/{len(l3)}"])
    return checks, ok


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def section_integrity(doc, checks) -> None:
    doc.h(2, "0. Integrity checks (run before any statistic)")
    doc.p("Each check re-derives a stored quantity from a more primitive source: the frozen "
          "sample sources, or the per-call JSONL written before aggregation. No API call is made.")
    doc.table(["Check", "Result"], checks)


def section_composition(doc, primary) -> None:
    doc.h(2, "1. Benchmark composition")
    body = []
    for level in LEVELS:
        lr = at_level(primary, level)
        v = sum(not r["ground_truth_valid"] for r in lr)
        body.append([f"L{level}", len(lr), v, len(lr) - v, rate(v, len(lr))])
    v = sum(not r["ground_truth_valid"] for r in primary)
    body.append(["All", len(primary), v, len(primary) - v, rate(v, len(primary))])
    doc.table(["Level", "Samples (n)", "Violations", "Valid", "Violation rate"], body)

    body = []
    for pattern in PATTERNS:
        cells = []
        for level in LEVELS:
            cell = [r for r in at_level(primary, level) if r["pattern"] == pattern]
            gens = Counter(r["generator"] for r in cell)
            viol = sum(not r["ground_truth_valid"] for r in cell)
            cells.append(f"{len(cell)} ({gens['claude']} Claude / {gens['deepseek']} DeepSeek; "
                         f"{viol} violations)")
        body.append([PATTERN_LABEL[pattern]] + cells)
    doc.p("Cell sizes by pattern and level (pre-registered 20 per cell, 10 per generator):")
    doc.table(["Pattern", "L1", "L2", "L3"], body)


def svr_cell(rows, field) -> str:
    out = outcomes(rows, field)
    k, n = sum(out), len(out)
    lo, hi = wilson_interval(k, n)
    return f"{rate(k, n)} {interval(lo, hi)}"


def section_svr(doc, primary, alternate) -> None:
    doc.h(2, "2. Structural Validity Rate by level (Wilson 95% intervals)")
    doc.p("Cell format: SVR (correct/n) [Wilson 95% CI]. Level 3 at N = "
          f"{CBO_THRESHOLDS[0]}. The All column pools the 177 samples.")
    body = []
    for name, field in GUARDRAILS + (BASELINE, HYBRID_AS_LOGGED):
        body.append([name] + [svr_cell(at_level(primary, lv), field) for lv in LEVELS]
                    + [svr_cell(primary, field)])
    doc.table(["Guardrail", "L1", "L2", "L3", "All"], body)
    doc.p("Sensitivity, Level 3 at N = "
          f"{CBO_THRESHOLDS[1]}. Ground truth, Symbolic and Hybrid are identical at both "
          "thresholds (section 0); only the neural judges, re-sampled at temperature 1.0, differ.")
    doc.table(["Guardrail", f"L3, N = {CBO_THRESHOLDS[0]}", f"L3, N = {CBO_THRESHOLDS[1]}"],
              [[name, svr_cell(at_level(primary, 3), field), svr_cell(alternate, field)]
               for name, field in GUARDRAILS + (BASELINE,)])


def error_cells(rows, field) -> tuple[str, str]:
    rs = usable(rows, field)
    c = confusion_counts([r["ground_truth_valid"] for r in rs], [verdict(r, field) for r in rs])
    return (f"{fnr(c):.3f} ({c.fn}/{c.fn + c.tp})", f"{fpr(c):.3f} ({c.fp}/{c.fp + c.tn})")


def section_errors(doc, primary) -> None:
    doc.h(2, "3. False-negative and false-positive rates by level (descriptive)")
    doc.p("FNR = missed violations / actual violations; FPR = wrongly rejected valid samples / "
          "actual valid samples. Cell format: rate (count/denominator).")
    for title, idx in (("False Negative Rate", 0), ("False Positive Rate", 1)):
        doc.p(f"**{title}**")
        body = []
        for name, field in GUARDRAILS + (BASELINE,):
            body.append([name] + [error_cells(at_level(primary, lv), field)[idx] for lv in LEVELS]
                        + [error_cells(primary, field)[idx]])
        doc.table(["Guardrail", "L1", "L2", "L3", "All"], body)


def paired_test(rows, field_a, field_b) -> dict:
    rs = [r for r in rows if r[field_a] is not None and r[field_b] is not None]
    truth = [r["ground_truth_valid"] for r in rs]
    a = [r[field_a] for r in rs]
    b = [r[field_b] for r in rs]
    result = mcnemar_exact(a, b, truth)
    pairs = [(int(x == t), int(y == t)) for x, y, t in zip(a, b, truth)]
    result["n_pairs"] = len(rs)
    result["diff"] = mean(p[0] - p[1] for p in pairs)
    result["ci"] = bootstrap_ci(lambda s: sum(p[0] - p[1] for p in s) / len(s), pairs, seed=0)
    return result


def section_mcnemar(doc, primary, alternate) -> dict:
    doc.h(2, "4. Primary inference: exact McNemar, Hybrid against each standalone guardrail")
    level_sets = {"L1": at_level(primary, 1), "L2": at_level(primary, 2),
                  "L3": at_level(primary, 3), f"L3 (N = {CBO_THRESHOLDS[1]})": alternate}
    alt = f"L3 (N = {CBO_THRESHOLDS[1]})"
    tests = {}
    for lk, rows in level_sets.items():
        for comp, field in COMPARATORS:
            tests[(lk, comp)] = paired_test(rows, "hybrid_majority", field)
    fam_a = [(lv, c) for lv in ("L1", "L2", "L3") for c in ("Symbolic", "Neural N-Raw")]
    families = {
        "m = 6 (pre-registered)": fam_a,
        "m = 8 (+ L3 at N = 14)": fam_a + [(alt, "Symbolic"), (alt, "Neural N-Raw")],
        "m = 9 (+ N-Graph)": fam_a + [(lv, "Neural N-Graph") for lv in ("L1", "L2", "L3")],
        "m = 12 (both)": fam_a + [(lv, "Neural N-Graph") for lv in ("L1", "L2", "L3")]
        + [(alt, c) for c, _ in COMPARATORS],
    }
    adjusted = {
        fam: holm_adjusted({f"{k[0]}|{k[1]}": tests[k]["p_value"] for k in members})
        for fam, members in families.items()
    }

    doc.p("**Family resolution.** Section 3.8 fixes the family at six tests: Hybrid versus "
          "Symbolic and Hybrid versus Neural, at each of the three levels. Level 3 is therefore "
          f"tested once, at N = {CBO_THRESHOLDS[0]} (the first pre-registered threshold), not twice; "
          "testing both thresholds would make eight tests. The pre-registered wording names no neural "
          "input configuration; N-Raw is the family's comparator. Both unspecified choices were "
          "made after the data existed, so section 4.1 re-corrects the family at every wider size.")
    body = []
    for key in fam_a:
        t = tests[key]
        adj = adjusted["m = 6 (pre-registered)"][f"{key[0]}|{key[1]}"]
        body.append([f"{key[0]}: Hybrid vs {key[1]}", t["n_pairs"], t["a_only"], t["b_only"],
                     t["n"], pval(t["p_value"]), pval(adj), "yes" if adj <= 0.05 else "no",
                     f"{signed(t['diff'])} {interval(*t['ci'])}"])
    doc.table(["Test", "Paired n", "Hybrid right, other wrong", "Other right, Hybrid wrong",
               "Discordant", "Exact p", "Holm p (m = 6)", "Reject at 0.05",
               "ΔSVR Hybrid − other [bootstrap 95% CI]"], body)

    doc.h(3, "4.1 Sensitivity of the conclusions to the family specification")
    order = [(lv, c) for lv in ("L1", "L2", "L3", alt) for c, _ in COMPARATORS]
    body = []
    for key in order:
        t = tests[key]
        cells = []
        for fam, members in families.items():
            if key in members:
                adj = adjusted[fam][f"{key[0]}|{key[1]}"]
                cells.append(f"{pval(adj)} ({'reject' if adj <= 0.05 else 'retain'})")
            else:
                cells.append("—")
        body.append([f"{key[0]}: Hybrid vs {key[1]}", f"{t['a_only']}/{t['b_only']}",
                     pval(t["p_value"])] + cells)
    doc.table(["Test", "Discordant (Hybrid/other)", "Exact p"]
              + [f"Holm p, {f}" for f in families], body)
    stable = all(
        (adjusted[f][f"{k[0]}|{k[1]}"] <= 0.05) == (adjusted["m = 6 (pre-registered)"][f"{k[0]}|{k[1]}"] <= 0.05)
        for f, members in families.items() for k in fam_a if k in members
    )
    doc.p("Every pre-registered test reaches the same decision in every family: "
          f"**{'yes' if stable else 'NO'}**. Section 0 shows why Level 3 at N = 14 adds no "
          "Hybrid-versus-Symbolic information: both verdicts and the ground truth are "
          "identical at the two thresholds.")

    doc.h(3, "4.2 Sensitivity to the Hybrid aggregation rule")
    body = []
    for lv in LEVELS:
        rows = at_level(primary, lv)
        for comp, field in COMPARATORS[:2]:
            logged = paired_test(rows, "hybrid_valid", field)
            maj = tests[(f"L{lv}", comp)]
            if (logged["a_only"], logged["b_only"], logged["n_pairs"]) != (maj["a_only"], maj["b_only"], maj["n_pairs"]):
                body.append([f"L{lv}: Hybrid vs {comp}",
                             f"n = {maj['n_pairs']}, {maj['a_only']}/{maj['b_only']}, p = {pval(maj['p_value'])}",
                             f"n = {logged['n_pairs']}, {logged['a_only']}/{logged['b_only']}, p = {pval(logged['p_value'])}"])
    doc.p("Tests whose counts differ when the Hybrid verdict is taken as logged (the 2-1 split "
          "left as None and the sample dropped) rather than re-aggregated by majority per section 3.6. "
          "Cell format: paired n, discordant counts Hybrid-only/other-only, exact p.")
    doc.table(["Test", "Majority (section 3.6, used above)", "As logged"], body)
    return tests


def section_cdi(doc, primary) -> dict:
    doc.h(2, "5. Constraint Decay Index under the three pre-registered definitions")
    doc.p("Ratio = SVR(L3)/SVR(L1), the primary definition (1 = no decay, below 1 = decay). "
          "Difference = SVR(L1) − SVR(L3) (positive = decay). Slope = OLS slope of SVR on level "
          "(negative = decay). Intervals: percentile bootstrap, B = 10,000, seed 0, resampling each "
          "level independently (metrics.bootstrap_cdi for the ratio, metrics.bootstrap_stratified "
          f"for the others). Level 3 at N = {CBO_THRESHOLDS[0]}.")
    points = {}
    body = []
    identity_holds = True
    for name, field in GUARDRAILS + (BASELINE,):
        outs = [outcomes(at_level(primary, lv), field) for lv in LEVELS]
        svrs = [mean(o) for o in outs]
        ratio, diff, slope = cdi_ratio(svrs[0], svrs[2]), cdi_diff(svrs[0], svrs[2]), cdi_slope(svrs)
        identity_holds &= abs(slope + diff / 2) < 1e-9
        r_ci = bootstrap_cdi(outs[0], outs[2], seed=0)
        d_ci = bootstrap_stratified([outs[0], outs[2]], lambda s: mean(s[0]) - mean(s[1]), seed=0)
        s_ci = bootstrap_stratified(outs, lambda s: cdi_slope([mean(x) for x in s]), seed=0)
        if field is not None or name == BASELINE[0]:
            points[name] = {"ratio": ratio, "diff": diff, "slope": slope, "svrs": svrs}
        body.append([name] + [rate(sum(o), len(o)) for o in outs]
                    + [f"{ratio:.3f} {interval(*r_ci)}" if ratio is not None else "undefined",
                       f"{diff:+.3f} {interval(*d_ci)}", f"{slope:+.3f} {interval(*s_ci)}"])
    doc.table(["Guardrail", "SVR L1", "SVR L2", "SVR L3", "CDI ratio [CI]",
               "CDI difference [CI]", "CDI slope [CI]"], body)
    doc.p("The baseline row is a reference, not a ranked mechanism: its CDI moves only because "
          "the violation base rate differs between levels (0.400 at L1, 0.474 at L3), which is the "
          "amount of apparent 'decay' or 'improvement' a judge with no discrimination would show.")
    doc.p("**Specification finding.** With levels at x = 1, 2, 3 the OLS slope equals "
          "(SVR(L3) − SVR(L1))/2 exactly: the Level 2 residual has zero leverage, so the slope never "
          "uses Level 2 and cannot detect non-monotonic decay, contrary to the rationale in section 3.8. "
          f"Slope = −difference/2 holds for every row above: **{'yes' if identity_holds else 'NO'}**. "
          "The slope ranking therefore equals the difference ranking by construction; the three "
          "definitions supply two independent rankings, not three.")

    names = [n for n, _ in GUARDRAILS]
    scores = {
        "ratio": {n: points[n]["ratio"] for n in names},          # higher = less decay
        "difference": {n: -points[n]["diff"] for n in names},     # lower difference = less decay
        "slope": {n: points[n]["slope"] for n in names},          # higher = less decay
    }

    def ranking(score: dict) -> str:
        ordered = sorted(score.items(), key=lambda kv: -kv[1])
        out = [ordered[0][0]]
        for (prev, ps), (name, s) in zip(ordered, ordered[1:]):
            out.append((" = " if abs(ps - s) < TIE else " > ") + name)
        return "".join(out)

    rankings = {d: ranking(s) for d, s in scores.items()}
    doc.p("**Ranking from least to most decay** (point estimates):")
    doc.table(["Definition", "Ranking"], [[d, r] for d, r in rankings.items()])
    same = len(set(rankings.values())) == 1
    doc.p(f"Rankings identical across the three definitions: **{'yes' if same else 'no'}**.")

    # Joint (paired) bootstrap: one resample of each level serves all
    # guardrails, so ranking uncertainty respects the pairing.
    mats = {lv: np.array([[verdict(r, f) == r["ground_truth_valid"] for _, f in GUARDRAILS]
                          for r in at_level(primary, lv)], dtype=float) for lv in LEVELS}
    rng = np.random.default_rng(0)
    svr = np.empty((B_BOOTSTRAP, 3, len(names)))
    for li, lv in enumerate(LEVELS):
        m = mats[lv]
        idx = rng.integers(0, len(m), size=(B_BOOTSTRAP, len(m)))
        svr[:, li, :] = m[idx].mean(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        boot = {"ratio": np.where(svr[:, 0, :] > 0, svr[:, 2, :] / svr[:, 0, :], np.nan),
                "difference": -(svr[:, 0, :] - svr[:, 2, :])}
    body = []
    reproduced = {}
    for d, arr in boot.items():
        point = np.array([scores[d][n] for n in names])
        ok = np.ones(B_BOOTSTRAP, dtype=bool)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                delta = arr[:, i] - arr[:, j]
                keep = ~np.isnan(delta)
                ok &= keep & (np.sign(np.where(np.abs(delta) < TIE, 0, delta))
                              == np.sign(0 if abs(point[i] - point[j]) < TIE else point[i] - point[j]))
                dv = delta[keep]
                lo, hi = np.percentile(dv, [2.5, 97.5])
                body.append([d, f"{names[i]} vs {names[j]}", signed(point[i] - point[j]),
                             interval(lo, hi),
                             f"{np.mean(dv > TIE):.3f} / {np.mean(np.abs(dv) <= TIE):.3f} / "
                             f"{np.mean(dv < -TIE):.3f}"])
        reproduced[d] = float(ok.mean())
    doc.p("**Ranking stability** (joint bootstrap, B = 10,000, seed 0; within each level one "
          "resample serves all four guardrails). Δ is on the less-decay-is-higher scale: ratio "
          "difference, or the negated CDI difference.")
    doc.table(["Definition", "Pair", "Point Δ", "95% CI of Δ",
               "Share of replicates first > / = / < second"], body)
    doc.table(["Definition", "Point ranking", "Share of replicates reproducing it exactly"],
              [[d, rankings[d], f"{reproduced[d]:.3f}"] for d in boot])
    doc.p("Slope is omitted from the stability table because its ranking is the difference "
          "ranking by construction (see the specification finding). The joint bootstrap draws its "
          "own random stream, so a pair involving Symbolic (constant at 1.000) reproduces the CDI "
          "interval of the other guardrail only to the third decimal; the intervals in the CDI "
          "table above are the authoritative ones.")
    return {"rankings": rankings, "points": points, "reproduced": reproduced}


def section_baseline(doc, primary) -> None:
    doc.h(2, "6. Neural guardrails against the always-VIOLATION baseline")
    doc.p("A judge that answers VIOLATION for every sample scores the violation rate. The "
          "paired differences below are bootstrap intervals on per-sample correctness "
          "(B = 10,000, seed 0). They are exploratory and outside the pre-registered test family.")
    body = []
    for scope, rows in [(f"L{lv}", at_level(primary, lv)) for lv in LEVELS] + [("All", primary)]:
        base = outcomes(rows, None)
        cells = [scope, len(rows), svr_cell(rows, None)]
        diffs = []
        for name, field in (("N-Raw", "neural_N-Raw_valid"), ("N-Graph", "neural_N-Graph_valid")):
            cells.append(svr_cell(rows, field))
            pairs = list(zip(map(int, outcomes(rows, field)), map(int, base)))
            lo, hi = bootstrap_ci(lambda s: sum(a - b for a, b in s) / len(s), pairs, seed=0)
            diffs.append(f"{signed(mean(a - b for a, b in pairs))} {interval(lo, hi)}")
        body.append(cells + diffs)
    doc.table(["Scope", "n", "Baseline SVR [Wilson]", "N-Raw SVR [Wilson]", "N-Graph SVR [Wilson]",
               "N-Raw − baseline [CI]", "N-Graph − baseline [CI]"], body)

    doc.p("Share of samples each guardrail judged VIOLATION, against the true violation share:")
    body = []
    for name, field in (("Ground truth (actual violations)", "ground_truth_valid"),) + GUARDRAILS:
        cells = [name]
        for rows in [at_level(primary, lv) for lv in LEVELS] + [primary]:
            rs = usable(rows, field)
            cells.append(rate(sum(not r[field] for r in rs), len(rs)))
        body.append(cells)
    doc.table(["Source", "L1", "L2", "L3", "All"], body)


def kappa_row(label, model, vote_lists) -> list:
    items = [v for v in vote_lists if len(v) == 3 and all(x is not None for x in v)]
    n = len(items)
    kappa = fleiss_kappa([[1 if x else 0 for x in v] for v in items])
    splits = [v for v in items if len(set(v)) > 1]
    to_violation = sum(1 for v in splits if sum(v) == 1)
    return [label, model, n, "n/a (all votes identical)" if np.isnan(kappa) else f"{kappa:.3f}",
            rate(n - len(splits), n), sum(1 for v in items if not any(v)),
            sum(1 for v in items if all(v)), to_violation, len(splits) - to_violation]


def robustness_votes(records, keep: set | None = None) -> tuple[dict, dict]:
    """``keep``: sample ids in the current benchmark. Votes for a superseded id
    (a sample re-parsed under a fresh index, see benchmark/repair.json) are
    left out, since that sample no longer exists in the results."""
    votes = defaultdict(lambda: defaultdict(list))
    models = {}
    for rec in records:
        batch = str(rec.get("batch_id", ""))
        if rec.get("kind") == "api_call" and batch.startswith("robustness-"):
            if keep is not None and rec["sample_id"] not in keep:
                continue
            # Keep the FIRST vote logged for each (batch, sample, vote_index).
            # A resumed orchestrator once re-ran the robustness stage (2026-09-25,
            # during the disclosed cell top-up) and appended duplicate votes; the
            # pre-registered votes are the earlier ones and are the ones analysed.
            seen = {i for i, _ in votes[batch][rec["sample_id"]]}
            if int(rec["vote_index"]) in seen:
                continue
            votes[batch][rec["sample_id"]].append((int(rec["vote_index"]), rec["parsed_verdict"]))
            models.setdefault(batch, rec["model_string"])
    ordered = {b: {s: [v for _, v in sorted(vs)] for s, vs in d.items()} for b, d in votes.items()}
    return ordered, models


def section_kappa(doc, primary, alternate, records) -> None:
    doc.h(2, "7. Inter-vote agreement (Fleiss' κ) and vote splits (descriptive)")
    doc.p("Each item is one sample judged three times. Splits are reported with direction, per "
          "section 3.6. Earlier console output grouped votes by (sample, batch) and so dropped "
          "every Level 3 sample (six votes across two thresholds) and pooled the robustness "
          "judge into the primary judge's figure; the values below replace it.")
    body = []
    # The judge is whatever model answered the neural batches in THIS run,
    # not a fixed name: a sensitivity pass may use a different judge.
    judge_models = Counter(
        rec["model_string"] for rec in records
        if rec.get("kind") == "api_call"
        and str(rec.get("batch_id", "")) in ("neural-N-Raw", "neural-N-Graph", "hybrid-stage2")
    )
    haiku = judge_models.most_common(1)[0][0].split("/")[-1] if judge_models else "unknown"
    for config in ("N-Raw", "N-Graph"):
        f = f"neural_{config}_votes"
        for label, rows in ([(f"L{lv}", at_level(primary, lv)) for lv in LEVELS]
                            + [(f"All 180 (L3 at N = {CBO_THRESHOLDS[0]})", primary),
                               (f"L3 re-draw at N = {CBO_THRESHOLDS[1]}", alternate)]):
            body.append(kappa_row(f"{config}, {label}", haiku, [r[f] for r in rows]))
    stage2 = [r["hybrid_logged"]["stage2_votes"] for r in primary if r["hybrid_logged"].get("stage2_votes")]
    body.append(kappa_row("Hybrid stage 2, samples reaching it", haiku, stage2))
    votes, models = robustness_votes(records, keep={r["sample_id"] for r in primary})
    for batch in sorted(votes):
        body.append(kappa_row(f"Robustness subset, {batch.split('-', 2)[2]}, "
                              f"{batch.split('-')[1]} judge", models[batch].split("/")[-1],
                              list(votes[batch].values())))
    doc.table(["Configuration", "Judge", "Items", "Fleiss κ", "Unanimous", "3-0 VIOLATION",
               "3-0 VALID", "2-1 → VIOLATION", "2-1 → VALID"], body)


def section_robustness(doc, primary, records, summary) -> None:
    doc.h(2, "8. Robustness 2 × 2: judge family × generator family (recomputed from raw JSONL)")
    votes, models = robustness_votes(records, keep={r["sample_id"] for r in primary})
    if "robustness-primary-N-Raw" not in votes:
        doc.p("Not run in this pass. The robustness stage belongs to the pre-registered primary run "
              "(run-20260913-015029); a judge-sensitivity pass re-judges the frozen benchmark only, "
              "and the existing subset data already provides the two-judge comparison.")
        return
    by_id = {r["sample_id"]: r for r in primary}
    subset = sorted(votes["robustness-primary-N-Raw"])
    same = all(set(v) == set(subset) for v in votes.values())
    comp = Counter((by_id[s]["generator"], by_id[s]["ground_truth_valid"]) for s in subset)
    levels = Counter(by_id[s]["level"] for s in subset)
    patterns = Counter(by_id[s]["pattern"] for s in subset)
    doc.p(f"Subset: {len(subset)} samples, pattern {', '.join(PATTERN_LABEL[p] for p in patterns)}, "
          f"{levels[1]}/{levels[2]}/{levels[3]} at L1/L2/L3; identical across all four judge × "
          f"configuration batches: {'yes' if same else 'NO'}. Violations: "
          f"{comp[('claude', False)]} Claude-generated, {comp[('deepseek', False)]} DeepSeek-generated; "
          f"valid: {comp[('claude', True)]} Claude, {comp[('deepseek', True)]} DeepSeek. "
          "Every batch holds three parsed votes per sample (no unparseable vote). Verdict = section 3.6 "
          "majority. Cell counts are 11 to 19, so the section is descriptive (section 3.8).")

    for config in ("N-Raw", "N-Graph"):
        doc.h(3, f"8.{1 if config == 'N-Raw' else 2} {config}")
        err, pooled, body = {}, {}, []
        for judge in ("primary", "robustness"):
            batch = f"robustness-{judge}-{config}"
            v = {s: majority(votes[batch][s]) for s in subset}
            err[judge] = {}
            cells = [f"{judge} ({models[batch].split('/')[-1]})"]
            fn_all = fp_all = nv_all = nd_all = 0
            for gen in GENERATORS:
                viol = [s for s in subset if by_id[s]["generator"] == gen and not by_id[s]["ground_truth_valid"]]
                vals = [s for s in subset if by_id[s]["generator"] == gen and by_id[s]["ground_truth_valid"]]
                missed = sum(v[s] is True for s in viol if v[s] is not None)
                decided = sum(v[s] is not None for s in viol)
                wrong = sum(v[s] is False for s in vals if v[s] is not None)
                decided_valid = sum(v[s] is not None for s in vals)
                vote_miss = sum(x is True for s in viol for x in votes[batch][s])
                err[judge][gen] = missed / decided
                fn_all, nv_all = fn_all + missed, nv_all + decided
                fp_all, nd_all = fp_all + wrong, nd_all + decided_valid
                cells += [rate(missed, decided), rate(vote_miss, 3 * len(viol)), rate(wrong, decided_valid)]
            pooled[judge] = (fn_all / nv_all, fp_all / nd_all)
            cells += [rate(fn_all, nv_all), rate(fp_all, nd_all)]
            body.append(cells)
        doc.table(["Judge", "FNR Claude", "Per-vote FNR Claude", "FPR Claude",
                   "FNR DeepSeek", "Per-vote FNR DeepSeek", "FPR DeepSeek",
                   "FNR pooled", "FPR pooled"], body)
        gap = {j: err[j]["claude"] - err[j]["deepseek"] for j in err}
        interaction = gap["primary"] - gap["robustness"]
        retest = sum(majority(votes[f"robustness-primary-{config}"][s]) == by_id[s][f"neural_{config}_valid"]
                     for s in subset)
        doc.table(["Quantity", "Value"], [
            ["Generator gap, primary judge (FNR Claude − FNR DeepSeek)", signed(gap["primary"])],
            ["Generator gap, control judge", signed(gap["robustness"])],
            ["Interaction (favouritism; positive = primary misses more of its own family)",
             signed(interaction)],
            ["Judge marginal, FNR (primary − control, pooled over generators)",
             signed(pooled["primary"][0] - pooled["robustness"][0])],
            ["Judge marginal, FPR (primary − control, pooled over generators)",
             signed(pooled["primary"][1] - pooled["robustness"][1])],
            ["Primary judge test-retest: subset re-judgement agrees with main-run verdict",
             rate(retest, len(subset))],
        ])
        stored = ((summary or {}).get("robustness") or {}).get(config)
        if stored:
            match = all(abs(stored["error_rates"][j][g] - err[j][g]) < 1e-12 for j in err for g in GENERATORS) \
                and abs(stored["interaction"] - interaction) < 1e-12
            doc.p(f"Error rates and interaction match summary.json: **{'yes' if match else 'NO'}**. "
                  "The summary's `marginal_strictness` field holds the per-judge generator gaps above, "
                  "not the judge marginal; the numbers are right and the label is wrong.")


def cell_table(doc, primary, keys, key_fn, label_fn) -> None:
    body = []
    for key in keys:
        cell = [r for r in primary if key_fn(r) == key]
        if not cell:
            continue
        viol = sum(not r["ground_truth_valid"] for r in cell)
        body.append([label_fn(key), len(cell), viol]
                    + [rate(sum(outcomes(cell, f)), len(outcomes(cell, f))) for _, f in GUARDRAILS + (BASELINE,)])
    doc.table(["Cell", "n", "Violations"] + [n for n, _ in GUARDRAILS] + ["Baseline"], body)


def section_cells(doc, primary) -> None:
    doc.h(2, "9. Descriptive cells (no inference; exact counts)")
    doc.p("Cell format: SVR (correct/n). Level 3 at N = 9.")
    doc.h(3, "9.1 Pattern × level")
    cell_table(doc, primary, [(p, lv) for p in PATTERNS for lv in LEVELS],
               lambda r: (r["pattern"], r["level"]), lambda k: f"{PATTERN_LABEL[k[0]]}, L{k[1]}")
    doc.h(3, "9.2 Generator × level")
    cell_table(doc, primary, [(g, lv) for g in GENERATORS for lv in LEVELS],
               lambda r: (r["generator"], r["level"]), lambda k: f"{GENERATOR_LABEL[k[0]]}, L{k[1]}")
    doc.h(3, "9.3 Generator × pattern × level")
    cell_table(doc, primary, [(g, p, lv) for g in GENERATORS for p in PATTERNS for lv in LEVELS],
               lambda r: (r["generator"], r["pattern"], r["level"]),
               lambda k: f"{GENERATOR_LABEL[k[0]]}, {PATTERN_LABEL[k[1]]}, L{k[2]}")


def section_cost(doc, rows, records, summary) -> None:
    doc.h(2, "10. Cost and execution time (secondary metrics)")
    cost = defaultdict(float)
    calls = Counter()
    keep = {r["sample_id"] for r in rows}
    for rec in records:
        if rec.get("kind") == "api_call" and (rec.get("sample_id") in keep or not rec.get("sample_id")):
            # calls for a superseded sample id (benchmark/repair.json) are spend, not checks
            calls[rec["batch_id"]] += 1
            if rec.get("reported_cost_usd") is not None:
                cost[rec["batch_id"]] += float(rec["reported_cost_usd"])
    checks = len(rows)
    doc.p(f"Cost per 1,000 checks uses the provider-reported cost of the calls each guardrail made "
          f"over the {checks} sample × threshold checks. All costed calls here were Claude Haiku 4.5 "
          "via OpenRouter, which reports cost per call.")
    doc.table(["Guardrail", "API calls", "Reported cost (USD)", "Cost per 1,000 checks (USD)"], [
        ["Symbolic", 0, "0.0000", "0.00"],
        ["Neural N-Raw", calls["neural-N-Raw"], f"{cost['neural-N-Raw']:.4f}",
         f"{cost['neural-N-Raw'] / checks * 1000:.2f}"],
        ["Neural N-Graph", calls["neural-N-Graph"], f"{cost['neural-N-Graph']:.4f}",
         f"{cost['neural-N-Graph'] / checks * 1000:.2f}"],
        ["Hybrid (stage 2 only)", calls["hybrid-stage2"], f"{cost['hybrid-stage2']:.4f}",
         f"{cost['hybrid-stage2'] / checks * 1000:.2f}"],
    ])
    times = [float(r["execution_time_ms"]) for r in records
             if r.get("kind") == "guardrail_call" and r.get("guardrail") == "Symbolic"]
    q = statistics.quantiles(times, n=4)
    doc.p(f"Symbolic Guardrail execution time over {len(times)} checks: median {statistics.median(times):.2f} ms "
          f"(interquartile range {q[0]:.2f}–{q[2]:.2f} ms, maximum {max(times):.2f} ms). Neural and Hybrid "
          "wall-clock time was not logged per check (the field is 0.0) and is dominated by the "
          "provider rate limit, so it is not reported as a property of the mechanism.")
    measured = (summary or {}).get("measured_cost", {})
    if measured:
        body = [[m, d["calls"], d["input"], d["output"], f"{d['usd']:.4f}",
                 "rate table" if d.get("estimated_calls") else "provider-reported"]
                for m, d in measured["by_model"].items()]
        body.append(["Total", sum(d["calls"] for d in measured["by_model"].values()), "", "",
                     f"{measured['total_usd']:.4f}", ""])
        doc.p("Run spend by model (summary.json):")
        doc.table(["Model", "Calls", "Input tokens", "Output tokens", "USD", "Cost source"], body)
    if summary and "elapsed_seconds" in summary:
        from datetime import datetime
        stamps = sorted(r["timestamp"] for r in records if r.get("timestamp"))
        span = (datetime.fromisoformat(stamps[-1]) - datetime.fromisoformat(stamps[0])).total_seconds()
        guard = summary.get("guard", {})
        api_calls = sum(1 for r in records if r.get("kind") == "api_call")
        doc.p(f"Run timing and budget: the orchestrator invocation that completed the run recorded "
              f"{summary['elapsed_seconds']:,.1f} s ({summary['elapsed_seconds'] / 60:.0f} minutes) in "
              f"summary.json; the first and last JSONL records ({stamps[0][:19]} and {stamps[-1][:19]} UTC) "
              f"are {span:,.0f} s ({span / 60:.0f} minutes) apart, a span that also covers the generation "
              f"stage interrupted and resumed on the same run id. API calls: {api_calls}. Measured spend "
              f"${measured.get('total_usd', float('nan')):.4f} against a hard ceiling of "
              f"${guard.get('ceiling_usd', float('nan')):.2f} (soft limit "
              f"${guard.get('soft_limit_usd', float('nan')):.2f}).")
    diff = (summary or {}).get("differential")
    if diff:
        doc.p(f"Differential test (stored): {diff['agreements']}/{diff['comparisons']} agreements, "
              f"{diff['disagreements']} disagreements; four comparisons per sample (L1, L2, and L3 at "
              "both thresholds), each comparing the validity verdict and the set of violated rules.")


def section_hybrid_stages(doc, primary) -> None:
    doc.h(2, "11. Hybrid Guardrail stage decomposition (descriptive)")
    doc.p("Stage 1 is the Symbolic Guardrail; stage 2 runs only on samples that pass it, judging the "
          "Service classes three times against the three-criterion rubric. \"Stage 2 run\" counts rows "
          "whose results-file flag `hybrid_stage2_checked` is true. Verdict = section 3.6 majority. "
          f"Level 3 at N = {CBO_THRESHOLDS[0]}.")
    body = []
    for scope, rows in [(f"L{lv}", at_level(primary, lv)) for lv in LEVELS] + [("All", primary)]:
        rejected1 = [r for r in rows if not r["hybrid_logged"]["stage1"]]
        passed = [r for r in rows if r["hybrid_logged"]["stage1"]]
        checked = [r for r in rows if r["hybrid_stage2_checked"]]
        votes = [r["hybrid_logged"].get("stage2_votes") or [] for r in checked]
        qualify = sum(1 for v in votes if v and all(x is True for x in v))
        not_qualify = sum(1 for v in votes if v and all(x is False for x in v))
        rejected2 = [r for r in checked if r["hybrid_majority"] is False]
        body.append([scope, len(rows), rate(len(rejected1), len(rows)),
                     sum(not r["ground_truth_valid"] for r in rejected1), len(passed),
                     rate(len(checked), len(rows)), qualify, not_qualify,
                     len(votes) - qualify - not_qualify, len(rejected2),
                     sum(r["ground_truth_valid"] for r in rejected2)])
    doc.table(["Scope", "n", "Rejected at stage 1", "Of which true violations", "Passed stage 1",
               "Stage 2 run", "Stage 2 3-0 QUALIFIES", "Stage 2 3-0 DOES_NOT_QUALIFY",
               "Stage 2 2-1 split", "Rejected at stage 2", "Of which structurally valid"], body)
    rejected = [r for r in primary if r["hybrid_stage2_checked"] and r["hybrid_majority"] is False]
    doc.p("Samples rejected at stage 2 (Q = QUALIFIES, N = DOES_NOT_QUALIFY, per vote): "
          + "; ".join(f"{r['sample_id']} ({'/'.join('Q' if x else ('N' if x is False else '?') for x in r['hybrid_logged']['stage2_votes'])})"
                      for r in rejected)
          + ". The ground truth is structural and carries no semantic label, so every stage-2 rejection "
            "of a sample that passed stage 1 is scored as a false positive: the benchmark cannot credit "
            "stage 2 with a correct semantic rejection.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path)
    parser.add_argument("--cbo-threshold", type=int, default=CBO_THRESHOLDS[0], choices=CBO_THRESHOLDS,
                        help="Level 3 threshold used in pooled figures and the test family")
    parser.add_argument("--log", type=Path, default=None,
                        help="run JSONL (defaults to the results file's sibling)")
    parser.add_argument("--artifacts", type=Path, default=None,
                        help="frozen benchmark directory (defaults to artifacts/<run-id>/benchmark)")
    parser.add_argument("--markdown", type=Path, default=None, help="also write the tables here")
    args = parser.parse_args()

    if not args.results.exists():
        print(f"No such results file: {args.results}")
        return 1
    run_id = args.results.name.replace("-results.json", "")
    log_path = args.log or args.results.with_name(f"{run_id}.jsonl")
    artifacts = args.artifacts or ROOT / "artifacts" / run_id / "benchmark"
    summary_path = args.results.with_name(f"{run_id}-summary.json")
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else None

    rows, primary, alternate, records = load(args.results, log_path, args.cbo_threshold)
    checks, ok = integrity(rows, records, artifacts)
    if not ok:
        for check in checks:
            print(" | ".join(map(str, check)))
        print("\nINTEGRITY FAILURE: the results file does not match its sources. No tables written.")
        return 2

    doc = Doc()
    doc.h(1, f"Results tables — {run_id}")
    doc.p(f"Generated by `python3 scripts/analyse_results.py {args.results.as_posix()} --markdown ...`; "
          "do not edit by hand. Sources: the results file, the run JSONL (per-vote verdicts written "
          "before aggregation), summary.json and the frozen benchmark. Positive class = VIOLATION. "
          f"Level 3 enters pooled figures and the test family at N = {args.cbo_threshold}. "
          "Bootstrap: percentile, B = 10,000, seed 0. Every rate carries its count and denominator.")
    section_integrity(doc, checks)
    section_composition(doc, primary)
    section_svr(doc, primary, alternate)
    section_errors(doc, primary)
    section_mcnemar(doc, primary, alternate)
    section_cdi(doc, primary)
    section_baseline(doc, primary)
    section_kappa(doc, primary, alternate, records)
    section_robustness(doc, primary, records, summary)
    section_cells(doc, primary)
    section_cost(doc, rows, records, summary)
    section_hybrid_stages(doc, primary)

    text = doc.text()
    print(text)
    if args.markdown:
        args.markdown.write_text(text, encoding="utf-8")
        print(f"wrote {args.markdown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
