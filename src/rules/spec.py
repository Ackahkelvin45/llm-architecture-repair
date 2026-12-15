"""Rule specifications for the three architectural patterns.

This module holds the RULE SPECIFICATIONS as data. It is deliberately the
only shared artefact between the ground-truth labeller (imperative Python)
and the Symbolic Guardrail (declarative Z3 encoding): both consume these
declarations, but neither shares rule-evaluation logic with the other.
Agreement between the two independent implementations is therefore an
empirical result (differential testing), not a definitional artifact.

Terminology matches the thesis exactly (Chapter 3, section 3.2.1):
- Patterns: Clean Architecture, Model-View-Controller, Hexagonal Architecture
- Roles: CA = presentation/application/domain/infrastructure;
  MVC = model/view/controller; Hexagonal = core/ports/adapters
- Levels: Level 1 (forbidden-edge), Level 2 (conditional),
  Level 3 (bounded-cardinality + global consistency)
- CBO thresholds: N = 9 (Shatnawi, 2010) and N = 14 (Sahraoui et al., 2000)

Clean Architecture forbidden edges follow the Dependency Rule (Martin,
2017): dependencies point inward, toward the domain. The infrastructure
ring is the OUTERMOST layer: it may depend on inner layers (dependency
inversion — infrastructure implements interfaces defined inward), while
inner layers must never depend on outer ones.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Layer / role vocabulary — identical to Chapter 3 section 3.2.1.
# ---------------------------------------------------------------------------

CLEAN_ARCHITECTURE = "clean_architecture"
MVC = "mvc"
HEXAGONAL = "hexagonal"

PATTERN_NAMES = {
    CLEAN_ARCHITECTURE: "Clean Architecture",
    MVC: "Model-View-Controller",
    HEXAGONAL: "Hexagonal Architecture",
}

CLEAN_ROLES = ("presentation", "application", "domain", "infrastructure")
MVC_ROLES = ("model", "view", "controller")
HEXAGONAL_ROLES = ("core", "ports", "adapters")

ROLES_BY_PATTERN = {
    CLEAN_ARCHITECTURE: CLEAN_ROLES,
    MVC: MVC_ROLES,
    HEXAGONAL: HEXAGONAL_ROLES,
}

# ---------------------------------------------------------------------------
# Level 1: forbidden-edge rules — inner layers must not depend on outer ones.
# Each entry is (source_role, target_role); source is the INNER (more central)
# role and target the OUTER role, so every entry is a Dependency Rule breach.
# ---------------------------------------------------------------------------

FORBIDDEN_EDGES: dict[str, tuple[tuple[str, str], ...]] = {
    CLEAN_ARCHITECTURE: (
        # the domain depends on nothing outward
        ("domain", "application"),
        ("domain", "presentation"),
        ("domain", "infrastructure"),
        # the application layer may not reach the presentation layer
        ("application", "presentation"),
        # presentation must not access the database (infrastructure) directly
        ("presentation", "infrastructure"),
    ),
    MVC: (
        # views must not touch models directly (all flow through controllers)
        ("view", "model"),
        # models must not depend on controllers or views
        ("model", "controller"),
        ("model", "view"),
    ),
    HEXAGONAL: (
        # the core depends only on ports, never on adapters
        ("core", "adapters"),
        # ports are declarations; they must not depend on the core or adapters
        ("ports", "core"),
        ("ports", "adapters"),
    ),
}

# ---------------------------------------------------------------------------
# Level 2: conditional rules. A rule fires only for ELEMENTS carrying a given
# property. Properties are declared per element (module/class) by the
# extractor from a fixed docstring convention; the graph records them at
# module granularity so conditioning is per element, not per role.
#
# Subsumption note: no conditional rule's (source, target) pair appears in
# the Level 1 forbidden set for its pattern, so each Level 2 rule adds
# discriminating power rather than duplicating a Level 1 rule.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ConditionalRule:
    """A rule that fires only for elements carrying `property_name`."""

    rule_id: str
    property_name: str
    source_role: str
    target_role: str
    description: str


CONDITIONAL_RULES: dict[str, tuple[ConditionalRule, ...]] = {
    CLEAN_ARCHITECTURE: (
        ConditionalRule(
            rule_id="CA-L2-1",
            property_name="transactional",
            source_role="application",
            target_role="infrastructure",
            description=(
                "An application element carrying the transactional property "
                "must not import the infrastructure layer directly; "
                "persistence goes through interfaces defined inward."
            ),
        ),
        ConditionalRule(
            rule_id="CA-L2-2",
            property_name="external",
            source_role="domain",
            target_role="presentation",
            description=(
                "A domain element carrying the external property (e.g. an "
                "integration gateway) must not import the presentation layer."
            ),
        ),
    ),
    MVC: (
        ConditionalRule(
            rule_id="MVC-L2-1",
            property_name="authenticated",
            source_role="view",
            target_role="controller",
            description=(
                "A view carrying the authenticated property must not import "
                "the controller layer directly; session checks go through "
                "the controller interface."
            ),
        ),
    ),
    HEXAGONAL: (
        ConditionalRule(
            rule_id="HX-L2-1",
            property_name="stateful",
            source_role="adapters",
            target_role="ports",
            description=(
                "An adapter carrying the stateful property must not import "
                "the ports layer directly; it depends on core-defined "
                "interfaces only."
            ),
        ),
    ),
}

# ---------------------------------------------------------------------------
# Level 3: bounded-cardinality (CBO) + global consistency.
# The cardinality rule bounds the Coupling Between Object classes metric:
# a class may be coupled to at most N other classes. Results are reported at
# both N = 9 and N = 14.
#
# The global consistency check (Symbolic Guardrail, mode 2): whether the
# FULL rule set is jointly satisfiable for a role assignment over free
# dependency graphs, reporting a minimal conflicting subset of rules when
# it is not.
# ---------------------------------------------------------------------------

CBO_THRESHOLDS: tuple[int, ...] = (9, 14)

# ---------------------------------------------------------------------------
# Composition-root exception (exception-aware specification, RQ4 project).
# A composition root instantiates concrete infrastructure and wires it into
# the application; Clean Architecture places Main in the outermost ring
# (Martin, 2017) and conformance tools express the case as an exception
# rule (HUSACCT, Pruijt et al., 2014). A module is a composition root when
# a name token AFTER its role prefix is one of these markers
# (presentation_main, model_wiring, presentation_composition_root). Whole
# tokens, not substrings: "domain" must never match "main". The exception
# lifts the Level 1 forbidden-edge rules only; Level 2 and 3 still apply.
# The marker set reproduces the sensitivity analysis of the original study
# (26 composition-root-only samples, 58 violations remaining).
# ---------------------------------------------------------------------------

COMPOSITION_ROOT_MARKERS: frozenset[str] = frozenset(
    {"wiring", "composition", "main", "bootstrap", "container", "factory", "root", "cli"}
)

COMPOSITION_ROOT_EXCEPTION_TEXT = (
    "Exception: a composition-root module, whose filename after the role "
    "prefix contains one of the words " + ", ".join(sorted(COMPOSITION_ROOT_MARKERS))
    + " (e.g. presentation_main.py), wires the application together and is "
    "exempt from the 'must not import' rules above."
)


@dataclass
class RuleSet:
    """Complete rule specification for one pattern."""

    pattern: str
    forbidden_edges: tuple[tuple[str, str], ...]
    conditional_rules: tuple[ConditionalRule, ...]
    cbo_thresholds: tuple[int, ...] = field(default_factory=lambda: CBO_THRESHOLDS)
    # empty = strict reading (original study); markers = exception-aware
    composition_root_markers: frozenset[str] = frozenset()

    @classmethod
    def for_pattern(cls, pattern: str, composition_root: bool = False) -> "RuleSet":
        return cls(
            pattern=pattern,
            forbidden_edges=FORBIDDEN_EDGES[pattern],
            conditional_rules=CONDITIONAL_RULES[pattern],
            composition_root_markers=COMPOSITION_ROOT_MARKERS if composition_root else frozenset(),
        )