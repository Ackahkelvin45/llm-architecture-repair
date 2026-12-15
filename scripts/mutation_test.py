"""Known-answer testing of the instrument by mutating real benchmark code.

    python3 scripts/mutation_test.py artifacts/<run-id>/benchmark \
        --markdown docs/writeup/MUTATION_TESTING.md

Re-extracting the benchmark twice shows that two mechanisms read the same
programs the same way. It cannot show that either reads them CORRECTLY,
and it cannot exercise a rule the benchmark never triggers: no class in the
frozen benchmark exceeds the coupling threshold, so the Level 3 cardinality
rule never fires and nothing in the study has ever tested it.

This suite supplies the missing evidence. Each mutation makes a small,
surgical change to a real sample whose effect on the label is known by
construction rather than by asking the labeller: adding a forbidden import
must create a Level 1 violation, declaring a property on a module that
already holds the conditional edge must create a Level 2 violation, and a
class coupled to one more peer than the threshold allows must create a
Level 3 violation while a class coupled to exactly the threshold must not.

Every mutant is then put through the full instrument, both extractors and
the labeller, and the observed label is compared with the predicted one.
A mutation the instrument fails to detect is a defect; a mutation it
reports when nothing should have changed is equally a defect. Both are
counted, and the detection rate carries a Wilson interval.

The suite writes nothing into the benchmark: mutants are built in memory
from the frozen sources and discarded.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples  # noqa: E402
from evaluation.metrics import wilson_interval  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from extractor.bytecode_extractor import BytecodeDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from rules.spec import (  # noqa: E402
    CBO_THRESHOLDS,
    CONDITIONAL_RULES,
    FORBIDDEN_EDGES,
    ROLES_BY_PATTERN,
    RuleSet,
)


TRIPLE_DOUBLE = chr(34) * 3
TRIPLE_SINGLE = chr(39) * 3


@dataclass
class Mutant:
    """One mutated sample and what the instrument is expected to say."""

    operator: str
    sample_id: str
    pattern: str
    level: int
    threshold: int
    sources: dict[str, str]
    expect_rule: str | None          # rule id that must appear, or None
    expect_absent: str | None = None  # rule id that must NOT appear
    note: str = ""


@dataclass
class Outcome:
    detected: int = 0
    missed: int = 0
    failures: list = field(default_factory=list)


# ---------------------------------------------------------------------------
# Helpers over a sample
# ---------------------------------------------------------------------------


def graph_of(sample_pattern: str, sources: dict[str, str]):
    return ASTDependencyExtractor(sample_pattern).extract(sources)


def module_path_by_role(sources: dict[str, str], pattern: str, role: str) -> str | None:
    """A file whose own name declares the wanted role."""
    for path in sorted(sources):
        stem = Path(path).stem.lower()
        if stem.startswith(f"{role}_") or stem == role:
            return path
    return None


def module_name_of(path: str) -> str:
    return ".".join(Path(path).with_suffix("").parts)


def class_names(sources: dict[str, str]) -> list[str]:
    import ast as _ast

    names = []
    for source in sources.values():
        try:
            tree = _ast.parse(source)
        except SyntaxError:
            continue
        names += [n.name for n in _ast.walk(tree) if isinstance(n, _ast.ClassDef)]
    return names


# ---------------------------------------------------------------------------
# Mutation operators
# ---------------------------------------------------------------------------


def inject_forbidden_edge(sample) -> list[Mutant]:
    """Add an import that a Level 1 rule forbids. The rule must then fire."""
    mutants = []
    graph = graph_of(sample.pattern, sample.sources)
    for source_role, target_role in FORBIDDEN_EDGES[sample.pattern]:
        rule_id = f"{sample.pattern}-L1-{source_role}->{target_role}"
        # only inject where the rule is not already violated
        already = any(
            graph.module_role(s) == source_role and graph.module_role(t) == target_role
            for s, t in graph.edges
        )
        if already:
            continue
        src_path = module_path_by_role(sample.sources, sample.pattern, source_role)
        tgt_path = module_path_by_role(sample.sources, sample.pattern, target_role)
        if not src_path or not tgt_path or src_path == tgt_path:
            continue
        target_module = Path(tgt_path).stem
        mutated = dict(sample.sources)
        mutated[src_path] = _insert_import(mutated[src_path], target_module)
        mutants.append(
            Mutant("inject forbidden edge", sample.sample_id, sample.pattern, 1,
                   CBO_THRESHOLDS[0], mutated, expect_rule=rule_id,
                   note=f"{Path(src_path).stem} -> {target_module}")
        )
    return mutants


def _insert_import(source: str, module: str) -> str:
    """Add an import at the first position Python allows.

    An import may not precede a ``from __future__`` statement, and a module
    docstring must remain the first statement, so the new line goes after
    both. The syntax tree tolerates a misplaced future import while the
    compiler rejects it, so injecting naively at the top would produce a
    mutant only one of the two extractors can read, and the difference
    would look like an extractor defect rather than a broken mutation.
    """
    lines = source.splitlines()
    insert_at = 0
    open_quote = ""
    for index, line in enumerate(lines):
        stripped = line.strip()
        if open_quote:
            if open_quote in stripped:
                open_quote = ""
                insert_at = index + 1
            continue
        if not stripped or stripped.startswith("#"):
            continue
        prefix = stripped[:3]
        if prefix == TRIPLE_DOUBLE or prefix == TRIPLE_SINGLE:
            if stripped.count(prefix) >= 2 and len(stripped) > 3:
                insert_at = index + 1
            else:
                open_quote = prefix
            continue
        if stripped.startswith("from __future__"):
            insert_at = index + 1
            continue
        break
    lines.insert(insert_at, "import " + module)
    return "\n".join(lines) + "\n"


def remove_forbidden_edge(sample) -> list[Mutant]:
    """Delete the offending import. The rule must stop firing."""
    mutants = []
    graph = graph_of(sample.pattern, sample.sources)
    for source_role, target_role in FORBIDDEN_EDGES[sample.pattern]:
        offending = [
            (s, t) for s, t in graph.edges
            if graph.module_role(s) == source_role and graph.module_role(t) == target_role
        ]
        if not offending:
            continue
        rule_id = f"{sample.pattern}-L1-{source_role}->{target_role}"
        # every module pair contributing to this rule must lose its import,
        # otherwise the rule legitimately keeps firing
        targets = {t.split(".")[-1] for _, t in offending}
        sources_to_edit = {s.split(".")[-1] for s, _ in offending}
        mutated = {}
        for path, text in sample.sources.items():
            if Path(path).stem not in sources_to_edit:
                mutated[path] = text
                continue
            mutated[path] = _strip_imports(text, targets)
        mutants.append(
            Mutant("remove forbidden edge", sample.sample_id, sample.pattern, 1,
                   CBO_THRESHOLDS[0], mutated, expect_rule=None, expect_absent=rule_id,
                   note=f"removed imports of {sorted(targets)}")
        )
    return mutants


def _strip_imports(source: str, modules: set[str]) -> str:
    """Delete whole import statements naming any of ``modules``.

    Deleting by line breaks two common shapes. A parenthesised
    ``from x import (a, b)`` spans several lines, and removing only the
    first orphans the rest; an import that is the sole statement of a
    function body leaves an empty block behind. Statements are therefore
    located by their line span and replaced with ``pass`` when they sit
    inside a block, or removed outright at module level.
    """
    import ast as _ast

    try:
        tree = _ast.parse(source)
    except SyntaxError:
        return source
    lines = source.splitlines()
    drop: dict[int, int] = {}  # start line (1-based) -> end line
    indents: dict[int, int] = {}
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Import):
            named = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, _ast.ImportFrom):
            named = [(node.module or "").split(".")[0]]
            named += [alias.name for alias in node.names]
        else:
            continue
        if not any(name in modules for name in named if name):
            continue
        drop[node.lineno] = max(node.end_lineno or node.lineno, node.lineno)
        indents[node.lineno] = node.col_offset

    if not drop:
        return source
    out: list[str] = []
    index = 1
    while index <= len(lines):
        if index in drop:
            if indents[index] > 0:
                out.append(" " * indents[index] + "pass")
            index = drop[index] + 1
            continue
        out.append(lines[index - 1])
        index += 1
    return "\n".join(out) + "\n"


def inject_conditional_property(sample) -> list[Mutant]:
    """Declare the property on a module that already holds the edge.

    The conditional rule fires only for an element carrying the property,
    so declaring it where the edge already exists must make the rule fire,
    and is the sharpest available test that conditioning works.
    """
    mutants = []
    graph = graph_of(sample.pattern, sample.sources)
    for rule in CONDITIONAL_RULES[sample.pattern]:
        holders = [
            s for s, t in graph.edges
            if graph.module_role(s) == rule.source_role
            and graph.module_role(t) == rule.target_role
            and rule.property_name not in graph.module_properties(s)
        ]
        if not holders:
            continue
        holder = sorted(holders)[0]
        path = next(
            (p for p in sample.sources if module_name_of(p) == holder), None
        )
        if path is None:
            continue
        mutated = dict(sample.sources)
        mutated[path] = mutated[path] + (
            "\n\nclass MutationProbeElement:\n"
            '    """Injected by the mutation suite.\n\n'
            f"    properties: {rule.property_name}\n"
            '    """\n'
        )
        mutants.append(
            Mutant("inject conditional property", sample.sample_id, sample.pattern, 2,
                   CBO_THRESHOLDS[0], mutated, expect_rule=rule.rule_id,
                   note=f"{holder} now carries '{rule.property_name}'")
        )
    return mutants


def remove_conditional_property(sample) -> list[Mutant]:
    """Strip a declared property. Rules keyed on it must stop firing."""
    mutants = []
    graph = graph_of(sample.pattern, sample.sources)
    for rule in CONDITIONAL_RULES[sample.pattern]:
        firing = [
            s for s, t in graph.edges
            if graph.module_role(s) == rule.source_role
            and graph.module_role(t) == rule.target_role
            and rule.property_name in graph.module_properties(s)
        ]
        if not firing:
            continue
        mutated = {}
        for path, text in sample.sources.items():
            kept = [
                line for line in text.splitlines()
                if not (line.strip().lower().startswith("properties:")
                        and rule.property_name in line.lower())
            ]
            mutated[path] = "\n".join(kept) + "\n"
        mutants.append(
            Mutant("remove conditional property", sample.sample_id, sample.pattern, 2,
                   CBO_THRESHOLDS[0], mutated, expect_rule=None, expect_absent=rule.rule_id,
                   note=f"removed '{rule.property_name}' declarations")
        )
    return mutants


def _probe_module(pattern: str, peers: int) -> str:
    """A self-contained module whose hub class couples to ``peers`` classes."""
    lines = ['"""Injected by the mutation suite."""', ""]
    for index in range(peers):
        lines += [f"class MutationPeer{index}:", "    pass", ""]
    lines += ["class MutationHub:", '    """Injected hub."""', "", "    def touch(self):"]
    if peers:
        for index in range(peers):
            lines.append(f"        _p{index} = MutationPeer{index}")
    else:
        lines.append("        pass")
    lines.append("")
    return "\n".join(lines)


def coupling_boundary(sample) -> list[Mutant]:
    """Couple a class to exactly the threshold, then to one more.

    The rule fires above the threshold, not at it, so the pair tests the
    boundary in both directions on real code. The Level 3 cardinality rule
    is never exercised by the benchmark itself, so without this it has
    never been tested at all.
    """
    mutants = []
    role = ROLES_BY_PATTERN[sample.pattern][0]
    graph = graph_of(sample.pattern, sample.sources)
    for threshold in CBO_THRESHOLDS:
        rule_id = f"{sample.pattern}-L3-CBO{threshold}"
        # Precondition: the injected hub must be the ONLY possible cause. A
        # sample that already holds a class above the threshold makes the
        # rule fire regardless of the hub, so the at-threshold prediction
        # ("nothing fires") is false for it and the above-threshold mutant
        # proves nothing. The 177-sample benchmark never breaches, so every
        # sample qualified there; the extended Level 3 set contains genuine
        # breaches, which is what exposed the missing precondition.
        if any(v > threshold for v in graph.cbo.values()):
            continue
        for peers, fires in ((threshold, False), (threshold + 1, True)):
            mutated = dict(sample.sources)
            mutated[f"{role}_mutation_probe.py"] = _probe_module(sample.pattern, peers)
            mutants.append(
                Mutant(
                    f"coupling {'above' if fires else 'at'} threshold",
                    sample.sample_id, sample.pattern, 3, threshold, mutated,
                    expect_rule=rule_id if fires else None,
                    expect_absent=None if fires else rule_id,
                    note=f"hub coupled to {peers} peers, N = {threshold}",
                )
            )
    return mutants


OPERATORS = (
    inject_forbidden_edge,
    remove_forbidden_edge,
    inject_conditional_property,
    remove_conditional_property,
    coupling_boundary,
)


# ---------------------------------------------------------------------------
# Running the mutants through the instrument
# ---------------------------------------------------------------------------


def evaluate(mutant: Mutant, extractor_name: str) -> tuple[bool, str]:
    """Return (behaved as predicted, explanation)."""
    extractor = (
        ASTDependencyExtractor(mutant.pattern) if extractor_name == "ast"
        else BytecodeDependencyExtractor(mutant.pattern)
    )
    try:
        graph = extractor.extract(mutant.sources)
    except SyntaxError as exc:
        return False, f"mutant did not parse: {exc}"
    label = GroundTruthLabeller(RuleSet.for_pattern(mutant.pattern)).label(
        graph, mutant.level, mutant.threshold
    )
    fired = {violation.rule_id for violation in label.violations}
    if mutant.expect_rule is not None:
        if mutant.expect_rule in fired:
            return True, ""
        return False, f"expected {mutant.expect_rule} to fire; fired {sorted(fired) or 'nothing'}"
    if mutant.expect_absent is not None:
        if mutant.expect_absent not in fired:
            return True, ""
        return False, f"expected {mutant.expect_absent} NOT to fire, but it did"
    return True, ""


def run(samples, limit_per_operator: int | None) -> dict:
    results: dict[str, dict[str, Outcome]] = {}
    built = Counter()
    for sample in samples:
        for operator in OPERATORS:
            name = operator.__name__
            if limit_per_operator and built[name] >= limit_per_operator:
                continue
            for mutant in operator(sample):
                built[mutant.operator] += 1
                built[name] += 1
                for extractor_name in ("ast", "bytecode"):
                    ok, why = evaluate(mutant, extractor_name)
                    bucket = results.setdefault(mutant.operator, {}).setdefault(
                        extractor_name, Outcome()
                    )
                    if ok:
                        bucket.detected += 1
                    else:
                        bucket.missed += 1
                        if len(bucket.failures) < 10:
                            bucket.failures.append(
                                (mutant.sample_id, mutant.note, why)
                            )
    return results


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


class Doc:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def h(self, level: int, text: str) -> None:
        self.lines += ["", "#" * level + " " + text, ""]

    def p(self, text: str) -> None:
        self.lines += [text, ""]

    def table(self, headers, body) -> None:
        self.lines.append("| " + " | ".join(headers) + " |")
        self.lines.append("|" + "|".join("---" for _ in headers) + "|")
        for row in body:
            self.lines.append("| " + " | ".join(str(c) for c in row) + " |")
        self.lines.append("")

    def text(self) -> str:
        return "\n".join(self.lines).strip() + "\n"


DESCRIPTIONS = {
    "inject forbidden edge":
        "An import forbidden by a Level 1 rule is added to a sample where that rule was "
        "not already violated. The rule must fire.",
    "remove forbidden edge":
        "Every import responsible for a Level 1 violation is deleted. The rule must stop firing.",
    "inject conditional property":
        "A property is declared on a module that already holds the conditional edge. The "
        "Level 2 rule fires only for elements carrying the property, so it must now fire.",
    "remove conditional property":
        "A declared property is stripped from the sample. Rules keyed on it must stop firing.",
    "coupling at threshold":
        "A class is coupled to exactly as many peers as the threshold allows, in a sample with no "
        "pre-existing breach. The rule fires above the threshold, not at it, so nothing must fire.",
    "coupling above threshold":
        "A class is coupled to one peer more than the threshold allows, in a sample with no "
        "pre-existing breach, so the injected class is the only possible cause. The rule must fire.",
}


def build_report(results: dict, sample_count: int) -> Doc:
    doc = Doc()
    doc.h(1, "Mutation testing — known-answer validation of the instrument")
    doc.p(
        "Generated by `python3 scripts/mutation_test.py`; do not edit by hand. Each mutation "
        "changes a real benchmark sample in a way whose effect on the label follows from the "
        "rule specification, not from the labeller's opinion. The mutant is then put through "
        "the whole instrument and the observed label compared with the predicted one. Mutants "
        "are built in memory; the frozen benchmark is not modified."
    )
    doc.p(
        "Two independent extractors are exercised separately, so a defect present in one but "
        "not the other is visible rather than averaged away."
    )

    body = []
    grand = Counter()
    for operator in sorted(results):
        for extractor_name in ("ast", "bytecode"):
            outcome = results[operator].get(extractor_name)
            if outcome is None:
                continue
            total = outcome.detected + outcome.missed
            low, high = wilson_interval(outcome.detected, total)
            grand[f"{extractor_name}_detected"] += outcome.detected
            grand[f"{extractor_name}_total"] += total
            body.append([
                operator,
                "AST" if extractor_name == "ast" else "Bytecode",
                total,
                f"{outcome.detected}/{total} ({outcome.detected / total:.3f})" if total else "—",
                f"[{low:.3f}, {high:.3f}]" if total else "—",
            ])
    doc.h(2, "1. Detection by mutation operator")
    doc.table(["Mutation", "Extractor", "Mutants", "Behaved as predicted", "Wilson 95% CI"], body)

    doc.h(2, "2. Overall")
    overall = []
    for extractor_name, label in (("ast", "AST extractor"), ("bytecode", "Bytecode extractor")):
        detected = grand[f"{extractor_name}_detected"]
        total = grand[f"{extractor_name}_total"]
        if not total:
            continue
        low, high = wilson_interval(detected, total)
        overall.append([label, total, f"{detected}/{total} ({detected / total:.3f})",
                        f"[{low:.3f}, {high:.3f}]"])
    doc.table(["Extractor", "Mutants", "Behaved as predicted", "Wilson 95% CI"], overall)
    doc.p(f"Mutants were derived from the {sample_count} frozen benchmark samples.")

    weakest = min(
        (
            (outcome.detected + outcome.missed, operator)
            for operator, per_extractor in results.items()
            for outcome in per_extractor.values()
        ),
        default=(0, ""),
    )
    if weakest[0]:
        doc.p(
            f"The operators are not equally powered, and the interval widths above show it. The "
            f"smallest cell is '{weakest[1]}' with {weakest[0]} mutants per extractor, because a "
            f"mutation can only be applied where its precondition already holds: a property can "
            f"only be stripped from a sample that declares one and holds the matching edge, and "
            f"few samples do. A perfect score on {weakest[0]} mutants is consistent with a true "
            f"detection rate materially below one, which is why the interval is reported beside "
            f"every rate and why the overall figure should not be read as though all operators "
            f"were equally tested."
        )

    doc.h(2, "3. What each mutation tests")
    doc.table(
        ["Mutation", "Prediction and what it exercises"],
        [[operator, DESCRIPTIONS.get(operator, "")] for operator in sorted(results)],
    )

    failures = [
        (operator, extractor_name, failure)
        for operator in sorted(results)
        for extractor_name, outcome in results[operator].items()
        for failure in outcome.failures
    ]
    doc.h(2, "4. Mutants that did not behave as predicted")
    if failures:
        doc.table(
            ["Mutation", "Extractor", "Sample", "Change", "What happened"],
            [[operator, extractor_name, f[0], f[1], f[2]]
             for operator, extractor_name, f in failures[:40]],
        )
    else:
        doc.p(
            "**None.** Every mutation produced the predicted label under both extractors, "
            "including the coupling boundary in both directions."
        )

    doc.h(2, "5. Why this matters for Level 3")
    doc.p(
        "No class in the frozen benchmark exceeds either coupling threshold, so the Level 3 "
        "cardinality rule never fires on real samples and no result in the study depends on it "
        "having worked. The boundary mutants are the only evidence that the rule is implemented "
        "correctly at all: they place a class at exactly the threshold, where nothing should "
        "fire, and at one above it, where the rule must. Reporting Level 3 results without this "
        "would leave an untested rule inside the mechanism."
    )
    return doc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark", type=Path)
    parser.add_argument("--markdown", type=Path, default=None)
    parser.add_argument("--limit-per-operator", type=int, default=None,
                        help="cap mutants per operator (default: use every sample)")
    args = parser.parse_args()

    samples = load_samples(args.benchmark)
    print(f"Building mutants from {len(samples)} samples ...")
    results = run(samples, args.limit_per_operator)
    doc = build_report(results, len(samples))
    print(doc.text())
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(doc.text(), encoding="utf-8")
        print(f"wrote {args.markdown}")

    missed = sum(
        outcome.missed
        for per_extractor in results.values()
        for outcome in per_extractor.values()
    )
    return 0 if missed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
