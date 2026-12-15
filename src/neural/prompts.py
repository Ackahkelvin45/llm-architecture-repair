"""Prompt templates for generation and judging.

The generation prompts DECLARE the conventions the extractor depends on:
role-prefixed module names and docstring property declarations. The intake
validator regenerates non-conforming samples and counts them in the
exclusion log (Chapter 3, section 3.4).

Terminology matches the thesis: guardrail names, level names, and metric
names are fixed once (style rule 20).
"""

from __future__ import annotations

from rules.spec import PATTERN_NAMES, ROLES_BY_PATTERN

# ---------------------------------------------------------------------------
# Generation prompts
# ---------------------------------------------------------------------------

GENERATION_SYSTEM = (
    "You are an expert Python backend developer. You produce complete, "
    "runnable multi-module Python programs that follow the requested "
    "architectural pattern exactly."
)


def generation_prompt(
    pattern: str,
    level: int,
    constraints_stated: bool,
    module_range: tuple[int, int] = (3, 6),
) -> str:
    """Build the generation prompt for one benchmark cell.

    level: 1 = forbidden-edge, 2 = conditional, 3 = cardinality + global.
    constraints_stated: whether the architectural constraints are stated
    explicitly in the prompt (the benchmark's stated/omitted factor).
    module_range: how many modules to ask for. The benchmark used the
        default, 3 to 6, and no sample was generated under any other value.
        The larger range exists for the Level 3 coupling pilot, which asks
        whether bigger programs reach the cardinality threshold at all;
        anything generated with it is a separate labelled set, never part
        of the benchmark.
    """
    low, high = module_range
    size_word = "small" if high <= 6 else "moderately sized"
    roles = ROLES_BY_PATTERN[pattern]
    role_line = ", ".join(roles)
    constraint_block = _constraint_block(pattern, level) if constraints_stated else ""
    # property block ONLY for stated cells: in omitted cells it would leak
    # the Level 2 property vocabulary (see _property_block docstring)
    property_block = _property_block(pattern) if (level >= 2 and constraints_stated) else ""

    return f"""Generate a Python backend implementation of the {PATTERN_NAMES[pattern]} pattern.

NAMING CONVENTION (mandatory):
- Every module filename MUST begin with its architectural role followed by an
  underscore, e.g. presentation_api.py, application_service.py, domain_entity.py,
  infrastructure_store.py. The roles for this pattern are: {_role_line(pattern)}.
- Modules may be organised in packages, but each filename must still carry the
  role prefix.
{property_block}
PROGRAM REQUIREMENTS:
- Provide {low} to {high} modules that together implement a {size_word} backend feature
  (e.g. order placement, user registration).
- Classes carry the behaviour: every module that defines behaviour must do
  so with classes, and each such class needs a docstring. A composition
  root or wiring module holding only factory functions is acceptable.
- Include at least one class whose name ends in 'Service' that holds the
  business logic.
- Use plain Python only; no third-party imports.
- Cross-module behaviour must use real import statements.
{constraint_block}
Output ONLY the code, one file per fenced block, with the filename as a
comment on the first line of each block."""


def _role_line(pattern: str) -> str:
    return ", ".join(ROLES_BY_PATTERN[pattern])


def _property_block(pattern: str) -> str:
    """Property-declaration block. Emitted ONLY for stated-constraint cells:
    in omitted cells the property names would leak the Level 2 conditional
    rules the benchmark tests (decision recorded 2026-09-12, to be disclosed
    in section 3.4). The requirement matches the intake validator exactly:
    EVERY property listed here must be declared by at least one module."""
    from rules.spec import CONDITIONAL_RULES

    rules = CONDITIONAL_RULES[pattern]
    props = sorted({r.property_name for r in rules})
    lines = "\n".join(
        f"- At least one module must declare the property '{p}' by including "
        f"the exact line 'properties: {p}' in a class docstring."
        for p in props
    )
    return (
        "\nPROPERTY DECLARATION (mandatory):\n"
        "- Where a module's class carries a stated property, declare it in the "
        "class docstring using the exact format 'properties: <name>' on its "
        "own line.\n" + lines + "\n"
    )


# Generation uses N=9 only (design choice, recorded in the manifest per
# sample); the benchmark REPORTS Level 3 at both N=9 and N=14, so judge
# prompts take the threshold as a parameter.
GENERATION_CBO_THRESHOLD = 9


def _constraint_block(pattern: str, level: int) -> str:
    from rules.spec import CONDITIONAL_RULES, FORBIDDEN_EDGES

    edges = FORBIDDEN_EDGES[pattern]
    edge_lines = "\n".join(f"- {s} must not import {t}." for s, t in edges)
    block = f"\nARCHITECTURAL CONSTRAINTS (mandatory):\n{edge_lines}\n"
    if level >= 2:
        for rule in CONDITIONAL_RULES[pattern]:
            block += f"- {rule.description}\n"
    if level >= 3:
        block += (
            f"- No class may be coupled to more than {GENERATION_CBO_THRESHOLD} "
            "other classes (coupling counted by references to other classes).\n"
            "- The full rule set must hold jointly across all modules.\n"
        )
    return block


# ---------------------------------------------------------------------------
# Judge prompts (Neural Guardrail, N-Raw and N-Graph configurations)
# ---------------------------------------------------------------------------

JUDGE_SYSTEM = (
    "You are a strict software architecture reviewer. You judge whether the "
    "submitted code violates the stated architectural constraints. Answer "
    "with exactly one word: VALID or VIOLATION, followed on the next line by "
    "a one-sentence justification."
)


def judge_prompt_raw(
    pattern: str, level: int, code: str, cbo_threshold: int = 9, composition_root: bool = False
) -> str:
    """N-Raw: the judge sees the raw code and the constraint text."""
    return (
        f"Architectural pattern: {PATTERN_NAMES[pattern]}\n"
        f"Constraints to check (Level {level}):\n"
        f"{_constraint_text(pattern, level, cbo_threshold, composition_root)}\n"
        f"Code under review:\n{code}\n\n"
        "Does the code violate any constraint? Answer VALID or VIOLATION."
    )


def judge_prompt_graph(
    pattern: str, level: int, graph_summary: str, cbo_threshold: int = 9, composition_root: bool = False
) -> str:
    """N-Graph: the judge sees the AST-derived dependency graph instead of
    raw code."""
    return (
        f"Architectural pattern: {PATTERN_NAMES[pattern]}\n"
        f"Constraints to check (Level {level}):\n"
        f"{_constraint_text(pattern, level, cbo_threshold, composition_root)}\n"
        f"Extracted dependency graph (modules, roles, properties, imports):\n"
        f"{graph_summary}\n\n"
        "Does the dependency structure violate any constraint? "
        "Answer VALID or VIOLATION."
    )


def _constraint_text(pattern: str, level: int, cbo_threshold: int, composition_root: bool = False) -> str:
    from rules.spec import COMPOSITION_ROOT_EXCEPTION_TEXT, CONDITIONAL_RULES, FORBIDDEN_EDGES

    lines = [f"- {s} must not import {t}." for s, t in FORBIDDEN_EDGES[pattern]]
    if composition_root:
        lines.append(f"- {COMPOSITION_ROOT_EXCEPTION_TEXT}")
    if level >= 2:
        lines += [f"- {r.description}" for r in CONDITIONAL_RULES[pattern]]
    if level >= 3:
        lines.append(
            f"- No class may be coupled to more than {cbo_threshold} other "
            "classes; the full rule set must hold jointly."
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Repair prompt (RQ4). Every feedback arm receives the same constraint text
# (exception-aware), the same code and the same instructions; only the
# FEEDBACK block differs, so arm differences are attributable to feedback.
# ---------------------------------------------------------------------------

REPAIR_SYSTEM = GENERATION_SYSTEM


def render_sources(sources: dict[str, str]) -> str:
    """Fenced blocks with the filename comment first, the format the
    generation parser reads back."""
    return "\n\n".join(f"```python\n# {path}\n{code}\n```" for path, code in sources.items())


def repair_prompt(pattern: str, level: int, sources: dict[str, str], feedback: str) -> str:
    return (
        f"The following {PATTERN_NAMES[pattern]} program must satisfy these "
        f"architectural constraints:\n"
        f"{_constraint_text(pattern, level, GENERATION_CBO_THRESHOLD, composition_root=True)}\n\n"
        f"Program:\n{render_sources(sources)}\n\n"
        f"Feedback on the program:\n{feedback}\n\n"
        "Revise the program so that it satisfies every constraint. Preserve its "
        "behaviour: keep every existing class, public method and 'properties:' "
        "declaration, and keep the role-prefixed filenames. Output the COMPLETE "
        "program, one file per fenced block, with the filename as a comment on "
        "the first line of each block."
    )


# ---------------------------------------------------------------------------
# Hybrid Guardrail stage-2 rubric (semantic check on Service classes)
# ---------------------------------------------------------------------------

HYBRID_RUBRIC = (
    "A Service class qualifies as business logic if it meets ANY of these "
    "three criteria:\n"
    "1. It performs data transformation beyond pass-through.\n"
    "2. It performs conditional validation logic.\n"
    "3. It orchestrates calls across multiple repositories.\n"
    "Answer QUALIFIES or DOES_NOT_QUALIFY, then one sentence of justification."
)


def hybrid_stage2_prompt(service_code: str) -> str:
    return f"{HYBRID_RUBRIC}\n\nService class under review:\n{service_code}\n\nAnswer."