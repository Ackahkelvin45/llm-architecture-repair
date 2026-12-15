"""Ground-truth labeller: imperative rule evaluation.

Independent implementation of the rule logic — plain loops and
conditionals over the dependency graph. Deliberately shares NO code with
the Symbolic Guardrail's declarative Z3 encoding. Disagreements between
the two are first-class diagnostic events (differential testing).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from extractor.ast_extractor import DependencyGraph
from rules.spec import CBO_THRESHOLDS, RuleSet


@dataclass
class Violation:
    rule_id: str
    level: int
    detail: str


@dataclass
class Label:
    """Ground-truth label for one sample at one level."""

    pattern: str
    level: int
    cbo_threshold: int
    valid: bool
    violations: list[Violation] = field(default_factory=list)


class GroundTruthLabeller:
    """Labels a dependency graph against the rule set, per level.

    Level 1: forbidden-edge rules only.
    Level 2: conditional rules (fire only for ELEMENTS carrying the property).
    Level 3: cardinality (CBO <= N) + global consistency over the full set.
    """

    def __init__(self, rule_set: RuleSet) -> None:
        self.rules = rule_set

    def label(self, graph: DependencyGraph, level: int, cbo_threshold: int | None = None) -> Label:
        violations: list[Violation] = []
        if level >= 1:
            violations += self._check_forbidden_edges(graph)
        if level >= 2:
            violations += self._check_conditional_rules(graph)
        if level >= 3:
            violations += self._check_cardinality(graph, cbo_threshold or CBO_THRESHOLDS[0])
            violations += self._check_global_consistency(graph, cbo_threshold or CBO_THRESHOLDS[0])
        return Label(
            pattern=self.rules.pattern,
            level=level,
            cbo_threshold=cbo_threshold or CBO_THRESHOLDS[0],
            valid=not violations,
            violations=violations,
        )

    # -- Level 1 ------------------------------------------------------------

    def _check_forbidden_edges(self, graph: DependencyGraph) -> list[Violation]:
        out = []
        for source_role, target_role in self.rules.forbidden_edges:
            # module-granular: any module with the source role importing any
            # module with the target role is a violation
            for (src_mod, tgt_mod) in graph.edges:
                if self._is_composition_root(src_mod):
                    continue  # exception-aware reading: wiring module exempt
                if graph.module_role(src_mod) == source_role and graph.module_role(tgt_mod) == target_role:
                    out.append(
                        Violation(
                            rule_id=f"{self.rules.pattern}-L1-{source_role}->{target_role}",
                            level=1,
                            detail=f"forbidden edge {source_role} -> {target_role} "
                                   f"({src_mod} -> {tgt_mod})",
                        )
                    )
        return out

    def _is_composition_root(self, module_name: str) -> bool:
        tokens = module_name.split(".")[-1].split("_")[1:]  # drop role prefix
        for token in tokens:
            if token in self.rules.composition_root_markers:
                return True
        return False

    # -- Level 2 ------------------------------------------------------------

    def _check_conditional_rules(self, graph: DependencyGraph) -> list[Violation]:
        out = []
        for rule in self.rules.conditional_rules:
            # fire only for ELEMENTS carrying the property: per module
            for (src_mod, tgt_mod) in graph.edges:
                if graph.module_role(src_mod) != rule.source_role:
                    continue
                if graph.module_role(tgt_mod) != rule.target_role:
                    continue
                if rule.property_name not in graph.module_properties(src_mod):
                    continue  # this element does not carry the property
                out.append(
                    Violation(
                        rule_id=rule.rule_id,
                        level=2,
                        detail=(
                            f"{src_mod} carries '{rule.property_name}' "
                            f"and imports {tgt_mod} ({rule.target_role})"
                        ),
                    )
                )
        return out

    # -- Level 3 ------------------------------------------------------------

    def _check_cardinality(self, graph: DependencyGraph, threshold: int) -> list[Violation]:
        out = []
        for class_name, cbo in graph.cbo.items():
            if cbo > threshold:
                out.append(
                    Violation(
                        rule_id=f"{self.rules.pattern}-L3-CBO{threshold}",
                        level=3,
                        detail=f"class {class_name} has CBO={cbo} > N={threshold}",
                    )
                )
        return out

    def _check_global_consistency(self, graph: DependencyGraph, threshold: int) -> list[Violation]:
        """Global check: the full rule set must hold jointly.

        In the imperative implementation this is simply the conjunction of
        all rule evaluations over the graph; a sample is globally consistent
        iff no rule at any level is violated.
        """
        all_violations = (
            self._check_forbidden_edges(graph)
            + self._check_conditional_rules(graph)
            + self._check_cardinality(graph, threshold)
        )
        if all_violations:
            return [
                Violation(
                    rule_id=f"{self.rules.pattern}-L3-GLOBAL",
                    level=3,
                    detail=f"rule set jointly violated ({len(all_violations)} rule(s))",
                )
            ]
        return []