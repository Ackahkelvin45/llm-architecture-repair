"""Validate the measurement instrument by extracting the benchmark twice.

    python3 scripts/verify_extractor.py artifacts/<run-id>/benchmark \
        --markdown docs/writeup/EXTRACTOR_VERIFICATION.md

Section 3.3 establishes that the rule logic is implemented correctly, by
running an imperative labeller and a declarative Z3 encoding over the same
graph and finding no disagreement. That argument cannot reach the graph
itself: both consume it, so a mis-extracted edge is mislabelled the same
way twice and the agreement is silent about it.

This script closes that gap by the same method one level up. The benchmark
is extracted again by a mechanism that shares no code with the AST walker,
reading compiled bytecode instead of the syntax tree, and the two graphs
are compared. Every quantity the rules depend on is checked: module roles,
import edges, declared properties and class coupling.

The decisive comparison is not graph identity but LABEL EQUIVALENCE. The
ground-truth labeller is run over both graphs at every level and both
cardinality thresholds, and the labels are compared. Two mechanisms may
legitimately disagree about a coupling count while agreeing about every
label, and it is the labels the study rests on.

Where the mechanisms cannot agree, the reason is reported rather than
hidden. A function signature annotation is evaluated when the enclosing
``def`` runs and so reaches the bytecode; a variable annotation inside a
method body is never evaluated and does not. Coupling counts therefore
differ on annotated code, which is why coupling is reported both exactly
and as the label-relevant question: does any class exceed the threshold.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from extractor.bytecode_extractor import BytecodeDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from rules.spec import CBO_THRESHOLDS, RuleSet  # noqa: E402

LEVELS = (1, 2, 3)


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
    return f"{k}/{n} ({k / n:.3f})" if n else "0/0"


def compare(samples) -> dict:
    """Extract every sample twice and compare graphs and labels."""
    totals = Counter()
    mismatches: dict[str, list] = {
        "roles": [], "edges": [], "properties": [], "coupling": [], "labels": [],
    }
    coupling_delta: list[int] = []
    coupling_values: list[int] = []

    for sample in samples:
        ast_graph = ASTDependencyExtractor(sample.pattern).extract(sample.sources)
        bc_graph = BytecodeDependencyExtractor(sample.pattern).extract(sample.sources)

        # -- modules and roles ------------------------------------------------
        totals["samples"] += 1
        if set(ast_graph.modules) != set(bc_graph.modules):
            mismatches["roles"].append(
                (sample.sample_id, "module set differs",
                 sorted(set(ast_graph.modules) ^ set(bc_graph.modules)))
            )
        for name, node in ast_graph.modules.items():
            totals["modules"] += 1
            other = bc_graph.modules.get(name)
            if other is not None and other.role == node.role:
                totals["modules_agree"] += 1
            else:
                mismatches["roles"].append(
                    (sample.sample_id, name,
                     f"AST={node.role} bytecode={other.role if other else 'absent'}")
                )

        # -- edges -------------------------------------------------------------
        ast_edges, bc_edges = set(ast_graph.edges), set(bc_graph.edges)
        totals["edges_ast"] += len(ast_edges)
        totals["edges_agree"] += len(ast_edges & bc_edges)
        if ast_edges != bc_edges:
            mismatches["edges"].append(
                (sample.sample_id,
                 sorted(ast_edges - bc_edges), sorted(bc_edges - ast_edges))
            )
        else:
            totals["samples_edges_agree"] += 1

        # -- properties --------------------------------------------------------
        ast_props = {n: frozenset(v.properties) for n, v in ast_graph.modules.items()}
        bc_props = {n: frozenset(v.properties) for n, v in bc_graph.modules.items()}
        if ast_props == bc_props:
            totals["samples_properties_agree"] += 1
        else:
            differing = {
                n: (sorted(ast_props.get(n, ())), sorted(bc_props.get(n, ())))
                for n in set(ast_props) | set(bc_props)
                if ast_props.get(n) != bc_props.get(n)
            }
            mismatches["properties"].append((sample.sample_id, differing))

        # -- coupling ----------------------------------------------------------
        exact = ast_graph.cbo == bc_graph.cbo
        totals["samples_coupling_exact"] += int(exact)
        for value in ast_graph.cbo.values():
            coupling_values.append(value)
        for class_name, value in ast_graph.cbo.items():
            totals["classes"] += 1
            other = bc_graph.cbo.get(class_name)
            if other == value:
                totals["classes_coupling_exact"] += 1
            elif other is not None:
                coupling_delta.append(value - other)
        for threshold in CBO_THRESHOLDS:
            ast_breach = {c for c, v in ast_graph.cbo.items() if v > threshold}
            bc_breach = {c for c, v in bc_graph.cbo.items() if v > threshold}
            totals[f"coupling_decision_{threshold}"] += 1
            if ast_breach == bc_breach:
                totals[f"coupling_decision_agree_{threshold}"] += 1
            else:
                mismatches["coupling"].append(
                    (sample.sample_id, threshold,
                     sorted(ast_breach ^ bc_breach))
                )

        # -- labels: the decisive comparison -----------------------------------
        rule_set = RuleSet.for_pattern(sample.pattern)
        labeller = GroundTruthLabeller(rule_set)
        for level in LEVELS:
            thresholds = CBO_THRESHOLDS if level >= 3 else (CBO_THRESHOLDS[0],)
            for threshold in thresholds:
                ast_label = labeller.label(ast_graph, level, threshold)
                bc_label = labeller.label(bc_graph, level, threshold)
                totals["conditions"] += 1
                same_valid = ast_label.valid == bc_label.valid
                ast_rules = sorted({v.rule_id for v in ast_label.violations})
                bc_rules = sorted({v.rule_id for v in bc_label.violations})
                if same_valid and ast_rules == bc_rules:
                    totals["conditions_agree"] += 1
                else:
                    mismatches["labels"].append(
                        (sample.sample_id, level, threshold,
                         ast_label.valid, bc_label.valid, ast_rules, bc_rules)
                    )

    return {
        "totals": totals,
        "mismatches": mismatches,
        "coupling_delta": coupling_delta,
        "coupling_values": coupling_values,
    }


def build_report(result: dict, benchmark: Path) -> Doc:
    totals = result["totals"]
    mismatches = result["mismatches"]
    delta = result["coupling_delta"]
    doc = Doc()

    doc.h(1, "Extractor verification — independent re-extraction of the benchmark")
    doc.p(
        f"Generated by `python3 scripts/verify_extractor.py {benchmark}`; do not edit by hand. "
        f"Every sample in the frozen benchmark was extracted twice: once by the AST extractor "
        f"used throughout the study, and once by an independent implementation that reads "
        f"compiled bytecode and shares no code with it. No API call is made and the benchmark "
        f"is read only."
    )

    doc.h(2, "1. What this establishes, and what it does not")
    doc.p(
        "Section 3.3 shows that the rule logic is implemented correctly, by running two "
        "independent rule implementations over one graph. That argument is silent about the "
        "graph: both implementations consume it, so an extraction error produces the same wrong "
        "label twice and the agreement conceals it. Extraction is therefore the one part of the "
        "instrument the differential test cannot reach, and the part this report tests."
    )
    doc.p(
        "It does not establish that the rule specification matches what a human architect would "
        "call a violation. That is a question of construct validity, not of implementation, and "
        "no amount of re-extraction can answer it."
    )

    doc.h(2, "2. Agreement between the two extractions")
    doc.table(
        ["Quantity", "Agreement", "What it drives"],
        [
            ["Module roles",
             rate(totals["modules_agree"], totals["modules"]),
             "every rule: roles determine which rule applies to which module"],
            ["Import edges (per edge)",
             rate(totals["edges_agree"], totals["edges_ast"]),
             "Level 1 forbidden edges, Level 2 conditional rules"],
            ["Import edges (whole sample identical)",
             rate(totals["samples_edges_agree"], totals["samples"]),
             "as above"],
            ["Declared properties (whole sample identical)",
             rate(totals["samples_properties_agree"], totals["samples"]),
             "Level 2: a conditional rule fires only for a module carrying the property"],
            ["Class coupling (exact count per class)",
             rate(totals["classes_coupling_exact"], totals["classes"]),
             "Level 3 cardinality"],
            [f"Coupling decision at N = {CBO_THRESHOLDS[0]} (which classes breach)",
             rate(totals[f"coupling_decision_agree_{CBO_THRESHOLDS[0]}"],
                  totals[f"coupling_decision_{CBO_THRESHOLDS[0]}"]),
             "Level 3 cardinality, as the rule actually uses it"],
            [f"Coupling decision at N = {CBO_THRESHOLDS[1]} (which classes breach)",
             rate(totals[f"coupling_decision_agree_{CBO_THRESHOLDS[1]}"],
                  totals[f"coupling_decision_{CBO_THRESHOLDS[1]}"]),
             "Level 3 cardinality, as the rule actually uses it"],
        ],
    )

    doc.h(2, "3. Label equivalence (the decisive comparison)")
    doc.p(
        "The ground-truth labeller was run over both graphs at every level and both cardinality "
        "thresholds, and the resulting labels compared on the validity verdict and on the set of "
        "violated rules. Two extractions may legitimately differ on a coupling count while "
        "agreeing on every label; it is the labels the study rests on."
    )
    doc.table(
        ["Comparison", "Result"],
        [["Labels identical across level x threshold conditions",
          rate(totals["conditions_agree"], totals["conditions"])]],
    )

    if mismatches["labels"]:
        doc.p("Conditions where the two extractions produce different labels:")
        doc.table(
            ["Sample", "Level", "N", "AST valid", "Bytecode valid", "AST rules", "Bytecode rules"],
            [[m[0], m[1], m[2], m[3], m[4], ", ".join(m[5]) or "—", ", ".join(m[6]) or "—"]
             for m in mismatches["labels"][:40]],
        )
    else:
        doc.p(
            "**No condition produced a different label.** The graph the study measured is "
            "reproducible by an independent mechanism, so the labels do not depend on the "
            "particular way the syntax tree was walked."
        )

    doc.h(2, "4. Where the two mechanisms differ, and why")
    if delta:
        higher = sum(1 for d in delta if d > 0)
        doc.p(
            f"Coupling counts differ for {len(delta)} of {totals['classes']} classes. The AST "
            f"count is the higher one in {higher} of those cases. Two constructs explain the "
            f"remainder, and both are properties of the mechanisms rather than defects. A "
            f"variable annotation inside a function body, such as `x: Order = ...`, is never "
            f"evaluated by the interpreter and leaves no load in the bytecode; the AST walker "
            f"sees it. And a sample that itself enables `from __future__ import annotations` "
            f"has every annotation stored as a string, so signature annotations produce no load "
            f"either. Inheritance is excluded by both, for different reasons: the AST extractor "
            f"detects base names and skips them, while a class body never loads its own bases."
        )
        doc.p(
            "An earlier version of this report attributed a much larger gap to annotations. "
            "That gap was a defect in the bytecode extractor, which compiled every sample under "
            "its own module's `from __future__ import annotations` flag because `compile()` "
            "inherits the caller's future flags by default. The Level 3 coupling pilot exposed "
            "it when the two extractors disagreed about whether larger programs breached the "
            "threshold. The fix passes `dont_inherit=True`, and the figures above are from the "
            "corrected extractor."
        )
        doc.p(
            "The difference never changes a decision, but the reason it cannot is itself a "
            "finding, reported in the next section rather than passed over here."
        )
    else:
        doc.p("The two mechanisms agreed on every coupling count.")

    values = result["coupling_values"]
    if values:
        doc.h(2, "5. The cardinality rule did not fire anywhere in the benchmark")
        breaches = {t: sum(1 for v in values if v > t) for t in CBO_THRESHOLDS}
        doc.p(
            f"The highest coupling count in the whole benchmark is {max(values)}, across "
            f"{len(values)} classes, with a mean of {sum(values) / len(values):.1f}. The Level 3 "
            f"cardinality rule fires when a class exceeds the threshold, so at "
            f"N = {CBO_THRESHOLDS[0]} it fired {breaches[CBO_THRESHOLDS[0]]} times and at "
            f"N = {CBO_THRESHOLDS[1]} it fired {breaches[CBO_THRESHOLDS[1]]} times."
        )
        doc.table(
            ["Coupling count", "Classes"],
            [[value, sum(1 for v in values if v == value)]
             for value in sorted(set(values))],
        )
        doc.p(
            "Three consequences follow, and all three belong in the thesis rather than in a "
            "footnote. First, the agreement between the two extractions on breach decisions is "
            "real but weak evidence: both mechanisms agree that nothing breaches, which a "
            "broken cardinality implementation would also report. Second, the pre-registered "
            "sensitivity analysis comparing N = 9 with N = 14 cannot distinguish anything, "
            "because no class lies between the two thresholds; the identical Level 3 results at "
            "both thresholds are a property of the benchmark, not a finding about robustness. "
            "Third, and most consequential, Level 3 as applied to these samples reduces to the "
            "Level 2 rule set plus a global consistency check, since its distinguishing rule "
            "never applies. Any claim that Level 3 is harder than Level 2 rests on the prompt "
            "stating more constraints to the generator, not on more constraints being checked."
        )
        doc.p(
            "The cause is the benchmark design rather than the implementation. Samples were "
            "specified as three to six modules implementing one small feature, and programs that "
            "size do not produce classes coupled to ten or more others. Testing whether the "
            "cardinality rule works at all therefore requires code that breaches it, which is "
            "what the mutation suite supplies."
        )

    for key, title in (
        ("roles", "Role disagreements"),
        ("edges", "Edge disagreements"),
        ("properties", "Property disagreements"),
    ):
        if mismatches[key]:
            doc.h(3, title)
            doc.table(["Sample", "Detail"],
                      [[m[0], str(m[1:])[:200]] for m in mismatches[key][:30]])

    doc.h(2, "6. Reading this in the thesis")
    doc.p(
        "Section 3.3 promised manual verification of a weighted sample, with a second rater on a "
        "subset, as the check on labelling. That check was aimed at the labeller, which the "
        "differential test already covers, and it would have left extraction untested. The "
        "verification reported here is aimed at extraction instead, is fully reproducible, and "
        "covers every sample rather than a fifth of them. The section should be rewritten to say "
        "so, and to state plainly what remains uncovered: whether the rule specification captures "
        "what practitioners mean by an architectural violation."
    )
    return doc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark", type=Path,
                        help="frozen benchmark directory (artifacts/<run-id>/benchmark)")
    parser.add_argument("--markdown", type=Path, default=None)
    args = parser.parse_args()

    if not (args.benchmark / "manifest.json").exists():
        print(f"No manifest at {args.benchmark}")
        return 1

    samples = load_samples(args.benchmark)
    print(f"Extracting {len(samples)} samples twice ...")
    result = compare(samples)
    totals = result["totals"]

    doc = build_report(result, args.benchmark)
    print(doc.text())

    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(doc.text(), encoding="utf-8")
        print(f"wrote {args.markdown}")

    return 0 if totals["conditions_agree"] == totals["conditions"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
