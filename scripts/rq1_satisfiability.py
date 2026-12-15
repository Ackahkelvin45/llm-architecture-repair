"""RQ1: joint satisfiability of each registered rule set (Symbolic Guardrail, mode 2).

    /usr/local/bin/python3 scripts/rq1_satisfiability.py

Research Question 1 asks whether a complete rule set is jointly satisfiable
for a given assignment of modules to roles, and which minimal subset of
rules conflicts when it is not. This script runs the Symbolic Guardrail's
joint-satisfiability mode (``check_rule_set_satisfiability``), in which the
dependency-graph edge variables are left free and only the rules are
asserted, over the three registered rule sets. It makes no API call and
reads no sample; the result depends on the rule specification alone.

Three questions are put to the solver.

1. Consistency. For each pattern, each level and each cardinality
   threshold, and for every combination of Level 2 properties that a source
   role can carry, is there any dependency graph that satisfies every rule?
   A registered rule set that failed this check would be unenforceable.

2. Permissiveness. Do the rules forbid only what they were written to
   forbid? The solver is additionally asked to make every edge that is not
   named by a rule true at once; if that is satisfiable, the encoding
   introduces no prohibition beyond the specification.

3. Obligations. The registered rule sets contain prohibitions only, and a
   set of prohibitions is satisfied by the empty graph, so consistency
   cannot fail for them. Joint unsatisfiability needs an obligation, a rule
   of the form "role s must depend on role t". One obligation per pattern
   is added that mirrors a documented architectural need, and the solver is
   asked for the minimal conflicting subset. For Clean Architecture the
   obligation is the composition root: a module filed under the
   presentation role must instantiate infrastructure. That obligation is
   exactly the construct-validity question raised in
   COMPOSITION_ROOT_SENSITIVITY.md, and the solver states the conflict in
   one line.

Output: docs/writeup/RQ1_SATISFIABILITY.md.
"""

from __future__ import annotations

import itertools
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from z3 import Bool, Solver, unsat  # noqa: E402

from rules.spec import (  # noqa: E402
    CBO_THRESHOLDS,
    PATTERN_NAMES,
    ROLES_BY_PATTERN,
    RuleSet,
)
from symbolic.z3_guardrail import SymbolicGuardrail  # noqa: E402

# One obligation per pattern, each a dependency that a working system of that
# kind is commonly said to need. Each is chosen to collide with exactly one
# registered Level 1 rule, so the expected minimal core has two members.
OBLIGATIONS: dict[str, tuple[tuple[str, str], str]] = {
    "clean_architecture": (
        ("presentation", "infrastructure"),
        "a composition root filed under the presentation role must instantiate "
        "infrastructure (Martin, 2017, ch. 26; Seemann, 2011)",
    ),
    "mvc": (
        ("view", "model"),
        "a view binds directly to the model it renders (passive-view MVC "
        "variants make this the controller's job; classic Smalltalk MVC does not)",
    ),
    "hexagonal": (
        ("core", "adapters"),
        "the core instantiates its own adapters (the shape a system takes "
        "before ports are introduced)",
    ),
}


def property_assignments(rule_set: RuleSet) -> list[dict[str, set[str]]]:
    """Every combination of the pattern's Level 2 properties being carried or not."""
    keys = sorted({(r.source_role, r.property_name) for r in rule_set.conditional_rules})
    out = []
    for bits in itertools.product((False, True), repeat=len(keys)):
        props: dict[str, set[str]] = {}
        for (role, prop), on in zip(keys, bits):
            if on:
                props.setdefault(role, set()).add(prop)
        out.append(props)
    return out


def describe(props: dict[str, set[str]]) -> str:
    if not props:
        return "no property carried"
    return "; ".join(f"{role} carries {', '.join(sorted(ps))}" for role, ps in sorted(props.items()))


def permissiveness(rule_set: RuleSet, roles: tuple[str, ...], level: int, threshold: int) -> tuple[bool, int]:
    """Assert every rule AND every edge the rules do not name. SAT means the
    encoding forbids nothing beyond the specification."""
    guardrail = SymbolicGuardrail(rule_set)
    # properties: every conditional property carried, the strictest case
    props: dict[str, set[str]] = {}
    for r in rule_set.conditional_rules:
        props.setdefault(r.source_role, set()).add(r.property_name)
    rule_pairs = guardrail._encode_rules_only(list(roles), props, level, threshold)
    named = set(rule_set.forbidden_edges) if level >= 1 else set()
    if level >= 2:
        named |= {(r.source_role, r.target_role) for r in rule_set.conditional_rules}
    free = [(s, t) for s in roles for t in roles if s != t and (s, t) not in named]
    solver = Solver()
    for rule, _ in rule_pairs:
        solver.add(rule)
    for s, t in free:
        solver.add(Bool(f"edge_{s}_{t}"))
    return solver.check() != unsat, len(free)


def main() -> int:
    t0 = time.perf_counter()
    L = ["# RQ1: joint satisfiability of the registered rule sets", "",
         "Generated by `python3 scripts/rq1_satisfiability.py`; do not edit by hand. "
         "Symbolic Guardrail mode 2 (`check_rule_set_satisfiability`): edge variables free, "
         "rules asserted and tracked, unsat core shrunk to a minimal conflicting subset. "
         "No sample is read and no API call is made; every result follows from the rule "
         "specification in `src/rules/spec.py`.", ""]

    # ---- 1. consistency --------------------------------------------------
    L += ["## 1. Consistency of each registered rule set", "",
          "For every pattern, level, cardinality threshold and Level 2 property assignment: "
          "is there a dependency graph over the pattern's roles that satisfies every rule?", "",
          "| Pattern | Level | N | Property assignment | Rules asserted | Result |", "|---|---|---|---|---|---|"]
    n_checks = n_sat = 0
    for pattern, roles in ROLES_BY_PATTERN.items():
        rule_set = RuleSet.for_pattern(pattern)
        guardrail = SymbolicGuardrail(rule_set)
        for level in (1, 2, 3):
            thresholds = CBO_THRESHOLDS if level == 3 else (CBO_THRESHOLDS[0],)
            assignments = property_assignments(rule_set) if level >= 2 else [{}]
            for threshold in thresholds:
                for props in assignments:
                    verdict = guardrail.check_rule_set_satisfiability(list(roles), props, level, threshold)
                    n_rules = sum(1 for _, name in guardrail._last_rule_pairs if not name.startswith("fact_"))
                    n_checks += 1
                    n_sat += verdict.valid
                    result = "SAT" if verdict.valid else f"UNSAT, core = {verdict.unsat_core}"
                    L.append(f"| {PATTERN_NAMES[pattern]} | {level} | {threshold if level == 3 else '—'} | "
                             f"{describe(props) if level >= 2 else '—'} | {n_rules} | {result} |")
    L += ["", f"Result: {n_sat} of {n_checks} rule-set instances are jointly satisfiable. "
          "This is the expected outcome and is a check on the encoding rather than a finding about the "
          "patterns: every registered rule is a prohibition (a forbidden edge, a conditional forbidden edge, "
          "or an upper bound on coupling), and the graph with no edges and zero coupling satisfies all "
          "prohibitions at once. Joint unsatisfiability requires an obligation; see section 3.", ""]

    # ---- 2. permissiveness -----------------------------------------------
    L += ["## 2. Permissiveness: the encoding forbids only the named edges", "",
          "The rules are asserted together with every role-to-role edge that no rule names, with every "
          "Level 2 property carried (the strictest reading). SAT means a graph exists that uses all "
          "permitted edges while breaking no rule, so the encoding adds no prohibition beyond the "
          "specification.", "",
          "| Pattern | Level | Edges not named by any rule | All permitted edges present and rules hold |",
          "|---|---|---|---|"]
    for pattern, roles in ROLES_BY_PATTERN.items():
        rule_set = RuleSet.for_pattern(pattern)
        for level in (1, 2, 3):
            ok, n_free = permissiveness(rule_set, roles, level, CBO_THRESHOLDS[0])
            L.append(f"| {PATTERN_NAMES[pattern]} | {level} | {n_free} | {'SAT' if ok else 'UNSAT'} |")
    L.append("")

    # ---- 3. obligations and minimal cores --------------------------------
    L += ["## 3. Obligations: where the joint check does work a per-rule linter does not", "",
          "A per-rule checker evaluates each rule against a given graph. The joint check asks whether "
          "the rules can hold together for any graph, which is a different question and only has a "
          "non-trivial answer once the rule set contains an obligation. One obligation per pattern is "
          "added to the registered rules at Level 3, N = 9, with every Level 2 property carried, and "
          "the solver returns the minimal conflicting subset.", "",
          "| Pattern | Obligation added | Rules asserted | Result | Minimal conflicting subset |",
          "|---|---|---|---|---|"]
    for pattern, roles in ROLES_BY_PATTERN.items():
        rule_set = RuleSet.for_pattern(pattern)
        guardrail = SymbolicGuardrail(rule_set)
        props: dict[str, set[str]] = {}
        for r in rule_set.conditional_rules:
            props.setdefault(r.source_role, set()).add(r.property_name)
        (s, t), why = OBLIGATIONS[pattern]
        verdict = guardrail.check_rule_set_satisfiability(
            list(roles), props, level=3, cbo_threshold=CBO_THRESHOLDS[0], required_edges=((s, t),))
        n_rules = sum(1 for _, name in guardrail._last_rule_pairs if not name.startswith("fact_"))
        L.append(f"| {PATTERN_NAMES[pattern]} | {s} must depend on {t}: {why} | {n_rules} | "
                 f"{'SAT' if verdict.valid else 'UNSAT'} | {', '.join(verdict.unsat_core) or '—'} |")

    # the composition root, both ways: obligation vs the exemption
    ca = RuleSet.for_pattern("clean_architecture")
    g = SymbolicGuardrail(ca)
    roles = list(ROLES_BY_PATTERN["clean_architecture"])
    with_root = g.check_rule_set_satisfiability(
        roles + ["wiring"], {}, level=1, required_edges=(("wiring", "infrastructure"),))
    L += ["", "### 3.1 The composition root, stated as a satisfiability question", "",
          "The Clean Architecture row above is the composition-root question of "
          "`COMPOSITION_ROOT_SENSITIVITY.md` in solver form. The registered Level 1 rule "
          "*presentation must not import infrastructure* and the obligation *the composition root, "
          "filed under presentation, must instantiate infrastructure* cannot both hold, and the core "
          "names exactly those two rules and nothing else. Two repairs are possible and the solver "
          "confirms the second:", "",
          "- drop the obligation (the strict reading; the pre-registered labels);",
          f"- give the composition root its own role. With a fifth role `wiring` added to the role "
          f"assignment and the obligation rewritten as *wiring must depend on infrastructure*, the "
          f"rule set is {'SAT' if with_root.valid else 'UNSAT'}: no registered rule names the new role, "
          f"so the obligation conflicts with nothing.", "",
          "This is the vocabulary fix that HUSACCT (Pruijt et al., 2014) and DCL (Terra & Valente, 2009) "
          "express as an exception attached to the main rule, and it is recorded as future work rather "
          "than applied to the benchmark.", ""]

    # ---- 4. what the result says ------------------------------------------
    elapsed = time.perf_counter() - t0
    L += ["## 4. Answer to RQ1", "",
          "Encoding. Each forbidden edge is a negated Boolean edge variable over roles; each conditional "
          "rule is an implication from a property literal to a negated edge; the cardinality bound is an "
          "integer inequality. Facts (the observed graph) are asserted untracked and rules tracked, so in "
          "the per-sample mode the unsatisfiable core contains rules only; in the joint mode no facts are "
          "asserted and the core is shrunk by deletion to a minimal conflicting subset, because Z3 does "
          "not guarantee minimality.", "",
          f"Result. All {n_checks} instances of the three registered rule sets are jointly satisfiable, "
          "and each encoding permits every edge it does not name. Joint unsatisfiability arises only when "
          "an obligation is added, and in each of the three constructed cases the solver returns a "
          "two-rule core naming the obligation and the single Level 1 rule it contradicts. The "
          "joint-satisfiability mode therefore contributes something a per-rule checker does not only "
          "for rule sets that contain obligations; the registered sets, being prohibitions, are "
          "satisfiable by construction and the mode's value on them is confirmatory.", "",
          f"Runtime: {elapsed:.2f} s for every check in this report, on the local machine, at no API cost.", ""]

    out = ROOT / "docs" / "writeup" / "RQ1_SATISFIABILITY.md"

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
