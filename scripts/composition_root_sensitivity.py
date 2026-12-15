"""Sensitivity analysis: the composition-root exemption.

    python3 scripts/composition_root_sensitivity.py

The Level 1 rule "presentation must not import infrastructure" fires on
the composition root, the module that instantiates concrete
infrastructure and wires it into the application, whenever that module's
filename carries the presentation prefix. The benchmark's role vocabulary
has no place for a composition root, so generators put it in the
presentation layer, and the rule fires. Clean Architecture's own account
(Martin, 2017) treats Main as the outermost component that legitimately
depends on everything, so whether these are violations is a question about
the rule specification, not about the code.

The pre-registered labels stand as the primary result. This script asks
what changes if a composition root is exempted from Level 1: every sample
whose ONLY violations are Level 1 edges leaving a wiring-like presentation
module is relabelled valid, and every guardrail is re-scored against the
relabelled ground truth. No verdict is changed, no API call is made; the
same logged verdicts are scored against a different answer key.

A guardrail that rejects composition roots, as the symbolic checker does
by construction, becomes a false-positive generator under the exemption.
That is the honest consequence and is reported as such.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from evaluation.metrics import wilson_interval  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from neural.guardrail import NeuralGuardrail  # noqa: E402
from rules.spec import CBO_THRESHOLDS, RuleSet  # noqa: E402

WIRING = re.compile(r"wiring|composition|main|bootstrap|container|factory|root|cli$", re.I)
majority = NeuralGuardrail._majority

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
RUNS = {
    "haiku": (ROOT / "results/raw/run-20260913-015029-results.json",
              ROOT / "results/raw/run-20260913-015029.jsonl"),
    "luna": (ROOT / "results/raw/run-20260916-093713-luna-results.json",
             ROOT / "results/raw/run-20260916-093713-luna.jsonl"),
}
GUARDRAILS = (("Symbolic", "symbolic_valid"), ("Neural N-Raw", "neural_N-Raw_valid"),
              ("Neural N-Graph", "neural_N-Graph_valid"), ("Hybrid", "hybrid_majority"))


def classify(samples) -> dict[str, dict]:
    """Per sample: original validity and validity under the exemption."""
    out = {}
    for s in samples:
        graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
        rule_set = RuleSet.for_pattern(s.pattern)
        label = GroundTruthLabeller(rule_set).label(graph, s.level, CBO_THRESHOLDS[0])
        l1_edges = [(a, b) for (a, b) in graph.edges
                    if any(graph.module_role(a) == sr and graph.module_role(b) == tr
                           for sr, tr in rule_set.forbidden_edges)]
        exempt_edges = [(a, b) for a, b in l1_edges if WIRING.search(a.split(".")[-1])]
        other_rules = {v.rule_id for v in label.violations
                       if "-L1-" not in v.rule_id and "GLOBAL" not in v.rule_id}
        remaining_l1 = [e for e in l1_edges if e not in exempt_edges]
        exempt_valid = label.valid or (not remaining_l1 and not other_rules)
        out[s.sample_id] = {
            "level": s.level, "generator": s.generator, "pattern": s.pattern,
            "valid": label.valid, "exempt_valid": exempt_valid,
            "composition_root_only": (not label.valid) and exempt_valid,
            "wiring_modules": sorted({a.split(".")[-1] for a, _ in exempt_edges}),
        }
    return out


def load_rows(results_path: Path, log_path: Path):
    rows = [r for r in json.loads(results_path.read_text())
            if r["level"] < 3 or r["cbo_threshold"] == CBO_THRESHOLDS[0]]
    hybrid_log = {}
    for line in log_path.read_text().splitlines():
        rec = json.loads(line)
        if rec.get("kind") == "guardrail_call" and rec.get("guardrail") == "Hybrid":
            hybrid_log[(rec["sample_id"], int(rec["cbo_threshold"]))] = rec["verdict"]
    for r in rows:
        v = hybrid_log[(r["sample_id"], r["cbo_threshold"])]
        r["hybrid_majority"] = (False if not v["stage1"]
                                else (True if not v.get("stage2_votes") else majority(v["stage2_votes"])))
    return rows


def score(rows, truth_field_of, field):
    tp = fn = tn = fp = 0
    for r in rows:
        v = r.get(field)
        if v is None:
            continue
        t = truth_field_of(r["sample_id"])
        if not t:
            tp += v is False; fn += v is not False
        else:
            tn += v is True; fp += v is not True
    n = tp + fn + tn + fp
    return n, tp + tn, fn, tp + fn, fp, tn + fp


def cell(k, n):
    if not n:
        return "—"
    lo, hi = wilson_interval(k, n)
    return f"{k / n:.3f} ({k}/{n}) [{lo:.2f}, {hi:.2f}]"


def main() -> int:
    samples = load_samples(BENCH)
    info = classify(samples)
    cr = [sid for sid, i in info.items() if i["composition_root_only"]]
    by_level = Counter(info[s]["level"] for s in cr)
    by_gen = Counter(info[s]["generator"] for s in cr)
    by_pat = Counter(info[s]["pattern"] for s in cr)
    n_viol = sum(1 for i in info.values() if not i["valid"])

    L = ["# Sensitivity analysis: the composition-root exemption", "",
         "Generated by `python3 scripts/composition_root_sensitivity.py`; do not edit by hand. "
         "No verdict is changed and no API call is made: the logged verdicts are re-scored against "
         "a relabelled answer key. The pre-registered labels remain the primary result.", "",
         "## 1. What the exemption is, and why it is a live question", "",
         "A composition root is the module that instantiates concrete infrastructure and wires it into "
         "the application. The benchmark's role vocabulary has no role for it, so generators file it "
         "under the presentation prefix (`presentation_main.py`, `presentation_composition_root.py`, "
         "`presentation_wiring.py`), and the Level 1 rule *presentation must not import infrastructure* "
         "fires. Under a strict layering reading that is a violation. Under Clean Architecture's own "
         "account, Main is the outermost component and legitimately depends on everything. The rule "
         "specification took the strict reading without stating it; this analysis shows what rides on "
         "that choice.", "",
         "A sample is exempted when its only violations are Level 1 edges whose source module name "
         f"matches `{WIRING.pattern}`. Everything else keeps its label.", "",
         "## 2. How much of the ground truth is affected", "",
         f"| Quantity | Count |", "|---|---|",
         f"| Samples labelled violation | {n_viol} of {len(info)} |",
         f"| Of which composition-root-only | {len(cr)} ({len(cr) / n_viol:.0%} of violations) |",
         f"| By level | " + ", ".join(f"L{k}: {v}" for k, v in sorted(by_level.items())) + " |",
         f"| By generator | " + ", ".join(f"{k}: {v}" for k, v in sorted(by_gen.items())) + " |",
         f"| By pattern | " + ", ".join(f"{k}: {v}" for k, v in sorted(by_pat.items())) + " |",
         f"| Violations remaining after exemption | {n_viol - len(cr)} |", ""]

    for judge, (res, log) in RUNS.items():
        rows = load_rows(res, log)
        model = {"haiku": "claude-haiku-4.5 (pre-registered primary)", "luna": "gpt-5.6-luna (sensitivity)"}[judge]
        L += [f"## 3.{'1' if judge == 'haiku' else '2'} Re-scored accuracy, judge = {model}", "",
              "Each guardrail's logged verdicts scored against the pre-registered labels and against the "
              "exempted labels. Positive class = VIOLATION. All 180 samples, Level 3 at N = 9.", "",
              "| Guardrail | SVR (labels) | SVR (exempted) | FNR (labels) | FNR (exempted) | FPR (labels) | FPR (exempted) |",
              "|---|---|---|---|---|---|---|"]
        for name, field in GUARDRAILS:
            a = score(rows, lambda s: info[s]["valid"], field)
            b = score(rows, lambda s: info[s]["exempt_valid"], field)
            L.append(f"| {name} | {cell(a[1], a[0])} | {cell(b[1], b[0])} | {cell(a[2], a[3])} | "
                     f"{cell(b[2], b[3])} | {cell(a[4], a[5])} | {cell(b[4], b[5])} |")
        # what each guardrail said on the composition-root-only samples
        L += ["", f"On the {len(cr)} composition-root-only samples, share each guardrail called VALID "
              "(i.e. agreed with the exemption):", "", "| Guardrail | Called VALID |", "|---|---|"]
        rmap = {r["sample_id"]: r for r in rows}
        for name, field in GUARDRAILS:
            k = sum(1 for s in cr if rmap[s].get(field) is True)
            L.append(f"| {name} | {cell(k, len(cr))} |")
        L.append("")

    L += ["## 4. Reading this", "",
          "Two things move in opposite directions, and both are real. The symbolic checker and the "
          "Hybrid reject every composition root, because the rule as encoded says to; under the "
          "exemption those rejections become false positives and their accuracy falls. The raw-code "
          "judges, which read the wiring module in context, largely accept it; under the exemption "
          "their missed-violation rates fall sharply. The graph judges reject every composition root, "
          "because the graph serialisation shows an edge with two role labels and nothing that marks "
          "the source as a wiring module.", "",
          "This is not a defect in any guardrail. It is a construct-validity question about the rule "
          "specification, surfaced by the extended Level 3 set, where every one of 19 violations was "
          "a composition root. The thesis should state which reading it adopts, report the primary "
          "result under the pre-registered labels, and present this table as the sensitivity of the "
          "conclusions to that reading. A benchmark that wants to avoid the question needs a role for "
          "the composition root in its vocabulary.", ""]
    out = ROOT / "docs" / "writeup" / "COMPOSITION_ROOT_SENSITIVITY.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
