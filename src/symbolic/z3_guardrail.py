"""Symbolic Guardrail: declarative Z3 encoding of the architectural rules.

Two distinct modes, matching the proposal:

1. **Per-sample oracle check** — the observed dependency graph is asserted
   as ground facts (untracked), rules are asserted and tracked; the
   unsatisfiable core therefore contains RULES ONLY, never facts.

2. **Joint-satisfiability check** — edge variables are left FREE (no facts
   asserted); only the rules are asserted. ``unsat`` means the rule set is
   jointly unsatisfiable for the given role assignment regardless of graph,
   and the returned core is a minimal conflicting subset of rules (made
   minimal by a deletion-based shrink loop, since Z3 cores are not
   guaranteed minimal).

The rule logic is declarative: conditionals are encoded as
``Implies(property_held, Not(edge))`` with property facts, and the CBO
bound is a real arithmetic comparison — no imperative evaluation of rule
logic on the Z3 side.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from z3 import (
    Bool,
    BoolRef,
    Implies,
    Int,
    IntVal,
    Not,
    Solver,
    unsat,
)

from extractor.ast_extractor import DependencyGraph
from rules.spec import CBO_THRESHOLDS, RuleSet


@dataclass
class SymbolicVerdict:
    valid: bool
    violated_rules: list[str] = field(default_factory=list)
    unsat_core: list[str] = field(default_factory=list)


class SymbolicGuardrail:
    """Encodes the rule set as SMT formulas and checks graphs against them."""

    def __init__(self, rule_set: RuleSet) -> None:
        self.rules = rule_set
        self._last_rule_pairs: list[tuple[BoolRef, str]] = []
        self._solver: Solver | None = None

    # -- public API -----------------------------------------------------------

    def check(self, graph: DependencyGraph, level: int, cbo_threshold: int | None = None) -> SymbolicVerdict:
        """Mode 1: per-sample oracle. Facts asserted untracked; rules tracked.
        The unsat core contains only violated rules."""
        threshold = cbo_threshold or CBO_THRESHOLDS[0]
        solver = Solver()
        solver.set(unsat_core=True)

        facts, rule_pairs = self._encode(graph, level, threshold)
        self._last_rule_pairs = rule_pairs
        self._solver = solver
        for fact in facts:
            solver.add(fact)  # untracked: facts are ground truth, not rules
        for rule, name in rule_pairs:
            solver.assert_and_track(rule, name)

        verdict = SymbolicVerdict(valid=True)
        if solver.check() == unsat:
            verdict.valid = False
            # Per-sample mode: report ALL violated rules (each is individually
            # checkable against the facts), not a minimal subset — a minimal
            # core here would hide violations that are redundant given others.
            # Minimality applies to the joint-satisfiability mode (mode 2),
            # where the core is a minimal conflicting subset of rules.
            violated = []
            for rule, name in rule_pairs:
                probe = Solver()
                for fact in facts:
                    probe.add(fact)
                probe.add(Not(rule))
                # Not(rule) conjoined with the facts is SAT iff the rule is
                # violated by the observed graph (the negation is consistent
                # with ground truth); unsat means the rule holds.
                if probe.check() != unsat:
                    violated.append(name)
            verdict.unsat_core = sorted(violated)
            verdict.violated_rules = verdict.unsat_core
        return verdict

    def check_rule_set_satisfiability(
        self,
        roles: list[str],
        properties: dict[str, set[str]],
        level: int,
        cbo_threshold: int | None = None,
        required_edges: tuple[tuple[str, str], ...] = (),
    ) -> SymbolicVerdict:
        """Mode 2: joint satisfiability over FREE dependency graphs.

        Edge variables are left free — the solver asks whether ANY graph over
        these roles can satisfy the full rule set. ``unsat`` means the rule
        set is internally inconsistent for this role assignment; the core is
        a minimal conflicting subset of rules.

        ``required_edges`` adds obligations ("role s must depend on role t")
        to the rule set, tracked under ``rule_MUST_{s}_{t}``. The registered
        rule sets contain prohibitions only, which the empty graph always
        satisfies; obligations are the construct that can make a rule set
        jointly unsatisfiable, and this parameter lets the joint check be
        exercised on them without altering the registered rules. With the
        default empty tuple the behaviour is unchanged.
        """
        threshold = cbo_threshold or CBO_THRESHOLDS[0]
        solver = Solver()
        solver.set(unsat_core=True)

        rule_pairs = self._encode_rules_only(roles, properties, level, threshold)
        for s, t in required_edges:
            if s in roles and t in roles:
                rule_pairs.append((Bool(f"edge_{s}_{t}"), f"rule_MUST_{s}_{t}"))
        self._last_rule_pairs = rule_pairs
        self._solver = solver
        for rule, name in rule_pairs:
            solver.assert_and_track(rule, name)

        verdict = SymbolicVerdict(valid=True)
        if solver.check() == unsat:
            verdict.valid = False
            core = self._shrink_to_minimal()
            verdict.unsat_core = sorted(core)
            verdict.violated_rules = verdict.unsat_core
        return verdict

    # -- encoding: per-sample (facts + rules) ---------------------------------

    def _encode(
        self,
        graph: DependencyGraph,
        level: int,
        threshold: int,
    ) -> tuple[list[BoolRef], list[tuple[BoolRef, str]]]:
        facts: list[BoolRef] = []
        rule_pairs: list[tuple[BoolRef, str]] = []

        def edge(s: str, t: str) -> BoolRef:
            return Bool(f"edge_{s}_{t}")

        # Facts (untracked): observed edges and observed properties.
        # Module-granular graph: derive role-level edge facts from module
        # edges via each module's role, and assert property facts per module.
        relevant_edges = set(self.rules.forbidden_edges)
        for rule in self.rules.conditional_rules:
            relevant_edges.add((rule.source_role, rule.target_role))
        # Exception-aware reading: edges leaving a composition root are not
        # evidence for the role-level edge facts the Level 1 rules constrain.
        markers = self.rules.composition_root_markers
        role_edges: set[tuple[str, str]] = set()
        for (src_mod, tgt_mod) in graph.edges:
            if markers & set(src_mod.split(".")[-1].split("_")[1:]):
                continue
            src_role = graph.module_role(src_mod)
            tgt_role = graph.module_role(tgt_mod)
            if src_role and tgt_role:
                role_edges.add((src_role, tgt_role))
        for s, t in relevant_edges:
            fact = Bool(f"edge_{s}_{t}")
            facts.append(fact if (s, t) in role_edges else Not(fact))
        for mod_name, node in graph.modules.items():
            for prop in node.properties:
                facts.append(Bool(f"prop_{mod_name}_{prop}"))

        # Level 1: forbidden edges — edge(s,t) must be false.
        if level >= 1:
            for s, t in self.rules.forbidden_edges:
                rule_pairs.append((Not(edge(s, t)), f"rule_L1_{s}_not_{t}"))

        # Level 2: conditionals as genuine implications over property facts,
        # per module: if THIS module carries the property, it must not hold
        # the forbidden edge.
        if level >= 2:
            for rule in self.rules.conditional_rules:
                for mod_name, node in graph.modules.items():
                    if node.role != rule.source_role:
                        continue
                    prop = Bool(f"prop_{mod_name}_{rule.property_name}")
                    edge_from_mod = Bool(f"edge_from_{mod_name}_to_{rule.target_role}")
                    # fact: does this module hold an edge to the target role?
                    holds = any(
                        graph.module_role(tgt) == rule.target_role
                        for (src, tgt) in graph.edges
                        if src == mod_name
                    )
                    facts.append(prop if rule.property_name in node.properties else Not(prop))
                    facts.append(edge_from_mod if holds else Not(edge_from_mod))
                    rule_pairs.append(
                        (Implies(prop, Not(edge_from_mod)),
                         f"rule_{rule.rule_id}_{mod_name}")
                    )

        # Level 3: cardinality as a real arithmetic comparison over an Int
        # variable constrained to the observed value.
        if level >= 3:
            for class_name, cbo in graph.cbo.items():
                cbo_var = Int(f"cbo_{class_name}")
                facts.append(cbo_var == IntVal(cbo))
                rule_pairs.append(
                    (cbo_var <= IntVal(threshold),
                     f"rule_L3_CBO{threshold}_{class_name}")
                )

        return facts, rule_pairs

    # -- encoding: rules only, free edge variables -----------------------------

    def _encode_rules_only(
        self,
        roles: list[str],
        properties: dict[str, set[str]],
        level: int,
        threshold: int,
    ) -> list[tuple[BoolRef, str]]:
        """Rules over free edge variables. Property assertions are tracked
        alongside rules because they are part of the role assignment: the
        question is whether the RULES can coexist given the properties."""
        rule_pairs: list[tuple[BoolRef, str]] = []

        def edge(s: str, t: str) -> BoolRef:
            return Bool(f"edge_{s}_{t}")

        if level >= 1:
            for s, t in self.rules.forbidden_edges:
                if s in roles and t in roles:
                    rule_pairs.append((Not(edge(s, t)), f"rule_L1_{s}_not_{t}"))

        if level >= 2:
            for rule in self.rules.conditional_rules:
                if rule.source_role not in roles or rule.target_role not in roles:
                    continue
                prop = Bool(f"prop_{rule.source_role}_{rule.property_name}")
                carries = rule.property_name in properties.get(rule.source_role, set())
                rule_pairs.append(
                    (Implies(prop, Not(edge(rule.source_role, rule.target_role))),
                     f"rule_{rule.rule_id}")
                )
                rule_pairs.append(
                    (prop if carries else Not(prop), f"fact_prop_{rule.rule_id}")
                )

        if level >= 3:
            # Over free graphs the cardinality bound is satisfiable iff the
            # threshold is at least 1 (a sparse graph always exists); the
            # binding case is the joint check with the L1/L2 rules. Encode
            # one free CBO variable at the threshold boundary.
            cbo_var = Int("cbo_free")
            rule_pairs.append(
                (cbo_var <= IntVal(threshold), f"rule_L3_CBO{threshold}")
            )

        return rule_pairs

    # -- minimal conflicting subset --------------------------------------------

    def _shrink_to_minimal(self) -> list[str]:
        """Deletion-based shrink: Z3's unsat core is not guaranteed minimal;
        drop assertions while the remaining set stays unsatisfiable."""
        core = {str(c) for c in self._solver.unsat_core()}
        changed = True
        while changed:
            changed = False
            for name in sorted(core):
                trial = core - {name}
                if not trial:
                    break
                probe = Solver()
                probe.set(unsat_core=True)
                for rule, rname in self._last_rule_pairs:
                    if rname in trial:
                        probe.assert_and_track(rule, rname)
                if probe.check() == unsat:
                    core = {str(c) for c in probe.unsat_core()}
                    changed = True
                    break
        return sorted(core)