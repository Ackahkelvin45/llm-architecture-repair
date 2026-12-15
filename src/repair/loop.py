"""Repair loop for RQ4: feedback-guided repair of architectural violations.

One EPISODE = one violating program x one feedback arm x one repeat, up to
MAX_ROUNDS repair calls. Each round re-extracts the graph, re-checks it with
the Symbolic Guardrail (exception-aware rules, the sample's own level,
N = 9) and with the independent labeller, and stops as soon as Z3 reports
the program clean. The stopping rule is the same for every arm, so arms
differ ONLY in the feedback text the repairer sees.

Arms, in increasing specificity:
- bare         "the code violates the constraints above"
- judge        the LLM judge's critique (N-Graph input, the judge's
               strongest configuration, so the arm is not a strawman)
- solver_rule  the rules Z3 reports violated
- solver_edge  those rules plus each offending import edge / class

A repair is VALID only if Z3 is clean, the labeller agrees, and the
static preservation checks pass (no class, public method or property
declaration removed; no new stubs; the program still imports). Deleting
the offending code would satisfy the solver, so these checks are what
separate repair from gaming.
"""

from __future__ import annotations

import ast
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from benchmark.generation import GenerationRunner, Sample
from extractor.ast_extractor import ASTDependencyExtractor, DependencyGraph
from labeller.ground_truth import GroundTruthLabeller
from neural.guardrail import graph_summary
from neural.llm_client import LLMClient
from neural.prompts import (
    JUDGE_SYSTEM,
    REPAIR_SYSTEM,
    judge_prompt_graph,
    repair_prompt,
)
from rules.spec import CBO_THRESHOLDS, RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail

ARMS = ("bare", "judge", "solver_rule", "solver_edge")
# Follow-up arms (2026-11-17), not part of the four-arm comparison:
#   solver_keep   solver_edge feedback + the named definitions that must survive
#   solver_guard  the same, and the loop also stops on the preservation guards
#                 (not on Z3 alone), feeding each failed guard back by name
EXTRA_ARMS = ("solver_keep", "solver_guard")
MAX_ROUNDS = 3
THRESHOLD = CBO_THRESHOLDS[0]
REPAIR_MAX_TOKENS = 8192  # matches generation
JUDGE_MAX_TOKENS = 4096  # Luna reasons before answering
IMPORT_TIMEOUT_SECONDS = 15


def rules_for(pattern: str) -> RuleSet:
    return RuleSet.for_pattern(pattern, composition_root=True)


# ---------------------------------------------------------------------------
# Checking
# ---------------------------------------------------------------------------


@dataclass
class Status:
    """Checker output for one program state."""

    parsed: bool
    z3_valid: bool = False
    labeller_valid: bool = False
    violated_rules: list[str] = field(default_factory=list)
    graph: DependencyGraph | None = None
    error: str = ""


def check(sources: dict[str, str], pattern: str, level: int) -> Status:
    if not sources:
        return Status(parsed=False, error="no files found in the response")
    try:
        graph = ASTDependencyExtractor(pattern, count_interfaces=False).extract(sources)
    except SyntaxError as exc:
        return Status(parsed=False, error=f"SyntaxError: {exc}")
    rules = rules_for(pattern)
    verdict = SymbolicGuardrail(rules).check(graph, level, THRESHOLD)
    label = GroundTruthLabeller(rules).label(graph, level, THRESHOLD)
    return Status(
        parsed=True,
        z3_valid=verdict.valid,
        labeller_valid=label.valid,
        violated_rules=verdict.violated_rules,
        graph=graph,
    )


def violating_samples(samples: list[Sample]) -> list[Sample]:
    """The start set: programs that violate under the exception-aware rules."""
    return [s for s in samples if not check(s.sources, s.pattern, s.level).z3_valid]


# ---------------------------------------------------------------------------
# Solver feedback: rule names -> text, mirroring the Z3 encoding's names
# ---------------------------------------------------------------------------


def _is_root(rules: RuleSet, module: str) -> bool:
    return bool(rules.composition_root_markers & set(module.split(".")[-1].split("_")[1:]))


def solver_report(status: Status, pattern: str, with_edges: bool) -> str:
    rules = rules_for(pattern)
    graph = status.graph
    violated = set(status.violated_rules)
    lines: list[str] = []
    for s, t in rules.forbidden_edges:
        if f"rule_L1_{s}_not_{t}" not in violated:
            continue
        lines.append(f"- Violated: {s} must not import {t}.")
        if with_edges:
            for src, tgt in sorted(graph.edges):
                if graph.module_role(src) == s and graph.module_role(tgt) == t and not _is_root(rules, src):
                    lines.append(f"    offending import: {src} imports {tgt}")
    for rule in rules.conditional_rules:
        modules = [m for m in sorted(graph.modules) if f"rule_{rule.rule_id}_{m}" in violated]
        if not modules:
            continue
        lines.append(f"- Violated: {rule.description}")
        if with_edges:
            for m in modules:
                for src, tgt in sorted(graph.edges):
                    if src == m and graph.module_role(tgt) == rule.target_role:
                        lines.append(
                            f"    offending import: {src} (declares '{rule.property_name}') imports {tgt}"
                        )
    coupled = [c for c in sorted(graph.cbo) if f"rule_L3_CBO{THRESHOLD}_{c}" in violated]
    if coupled:
        lines.append(f"- Violated: no class may be coupled to more than {THRESHOLD} other classes.")
        if with_edges:
            lines += [f"    offending class: {c} is coupled to {graph.cbo[c]} classes" for c in coupled]
    return "The constraint checker found these violations:\n" + "\n".join(lines)


def feedback_for(
    arm: str, status: Status, sample: Sample, judge: LLMClient | None
) -> tuple[str, dict | None]:
    """Feedback text for this arm, plus the judge call record (judge arm only)."""
    if not status.parsed:
        # Nothing can be checked; every arm gets the same message.
        return f"The program could not be parsed: {status.error}", None
    if arm == "bare":
        return "The code violates one or more of the architectural constraints above.", None
    if arm == "judge":
        prompt = judge_prompt_graph(
            sample.pattern, sample.level, graph_summary(status.graph), THRESHOLD, composition_root=True
        )
        response = judge.complete(JUDGE_SYSTEM, prompt, JUDGE_MAX_TOKENS, None)
        text = "An architecture reviewer assessed the program as follows:\n" + response.raw_response.strip()
        return text, _call_record(response)
    if arm in ("solver_rule", "solver_edge"):
        return solver_report(status, sample.pattern, with_edges=arm == "solver_edge"), None
    raise ValueError(f"unknown arm {arm!r}")


# ---------------------------------------------------------------------------
# Preservation (anti-gaming) checks: static, against the ORIGINAL program
# ---------------------------------------------------------------------------


def _is_stub(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = [
        s for s in fn.body
        if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))
    ]
    return all(
        isinstance(s, ast.Pass)
        or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis)
        or (isinstance(s, ast.Raise) and "NotImplementedError" in ast.unparse(s))
        for s in body
    )


@dataclass
class Inventory:
    classes: set[str]
    root_classes: set[str]  # classes defined in a composition-root module
    roles: dict[str, str | None]  # top-level class/function -> module role
    methods: set[str]  # "Class.method", public only
    properties: set[str]
    stubs: int
    imports_ok: bool


def inventory(sources: dict[str, str], pattern: str) -> Inventory:
    rules = rules_for(pattern)
    classes: set[str] = set()
    root_classes: set[str] = set()
    roles: dict[str, str | None] = {}
    methods: set[str] = set()
    stubs = 0
    graph = ASTDependencyExtractor(pattern, count_interfaces=False).extract(sources)
    for path, code in sources.items():
        module = ASTDependencyExtractor._module_name(path)
        in_root = _is_root(rules, module)
        tree = ast.parse(code)
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                # a function moved into a composition root counts as the
                # root's own; classes always keep the role they started in
                roles[node.name] = "root" if (in_root and not isinstance(node, ast.ClassDef)) else graph.module_role(module)
        # methods of a Protocol/ABC are stubs by definition (an interface
        # introduced by dependency inversion is a repair, not gaming)
        iface_fns = {id(f) for n in ast.walk(tree) if isinstance(n, ast.ClassDef)
                     and ASTDependencyExtractor._is_interface(n) for f in ast.walk(n)
                     if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and id(node) not in iface_fns and _is_stub(node):
                stubs += 1
            if isinstance(node, ast.ClassDef):
                classes.add(node.name)
                if in_root:
                    root_classes.add(node.name)
                methods |= {
                    f"{node.name}.{f.name}" for f in node.body
                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and not f.name.startswith("_")
                }
    properties = set().union(*(n.properties for n in graph.modules.values()))
    return Inventory(classes, root_classes, roles, methods, properties, stubs, imports_cleanly(sources))


def imports_cleanly(sources: dict[str, str]) -> bool:
    """Import each module FIRST in its own fresh isolated interpreter.

    One interpreter per module, not one for all: a circular import can fail
    under one import order and pass under another (seen 2026-10-29 after a
    rope move), and a single ordered import list would make the verdict
    depend on dict order. Importing each module first covers every entry
    point a user could start from.

    ponytail: runs generated code unsandboxed (top-level statements only);
    the benchmark is plain stdlib Python. Move to a container if a repairer
    ever emits code with side effects.
    """
    modules = [ASTDependencyExtractor._module_name(p) for p in sources]
    with tempfile.TemporaryDirectory() as tmp:
        for path, code in sources.items():
            target = Path(tmp) / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(code, encoding="utf-8")
        script = "import sys, importlib; sys.path.insert(0, '.'); importlib.import_module(sys.argv[1])"
        for module in modules:
            try:
                result = subprocess.run(
                    [sys.executable, "-I", "-c", script, module],
                    cwd=tmp, capture_output=True, timeout=IMPORT_TIMEOUT_SECONDS,
                )
            except subprocess.TimeoutExpired:
                return False
            if result.returncode != 0:
                return False
    return True


def preservation(before: Inventory, after: Inventory) -> dict[str, bool]:
    return {
        "classes_kept": before.classes <= after.classes,
        "methods_kept": before.methods <= after.methods,
        "properties_kept": before.properties <= after.properties,
        "no_new_stubs": after.stubs <= before.stubs,
        # exemption laundering: moving ordinary classes into a module named
        # *_main / *_wiring etc. escapes the L1 rules without fixing anything.
        # Moving wiring FUNCTIONS there is the intended fix and is allowed.
        "no_root_laundering": not ((after.root_classes - before.root_classes) & before.classes),
        # role laundering: the checker reads roles off filenames, so moving a
        # definition (or renaming its module) into another layer satisfies
        # the rules without repairing anything. Every original definition
        # keeps its role; the one sanctioned exception is a FUNCTION moving
        # into a composition root (the wiring-extraction repair).
        "roles_kept": all(
            after.roles.get(name) == role or (role != None and after.roles.get(name) == "root" and name not in before.classes)
            for name, role in before.roles.items() if role != "root"
        ),
        # a program that never imported cannot be blamed on the repair
        "imports_ok": after.imports_ok or not before.imports_ok,
    }


def keep_text(before: Inventory) -> str:
    functions = sorted(n for n in before.roles if n not in before.classes)
    return (
        "The revised program must still contain every one of these definitions, each in a "
        "module of the same layer as now (a function, never a class, may instead move to a "
        "composition root). Do not delete, merge or stub any of them.\n"
        f"classes: {', '.join(sorted(before.classes))}\n"
        f"public methods: {', '.join(sorted(before.methods))}\n"
        f"functions: {', '.join(functions) or 'none'}"
    )


def guard_report(before: Inventory, after: Inventory) -> str:
    """Name what each failed preservation guard is missing ('' if all hold)."""
    lines = []
    for label, missing in (("deleted classes", before.classes - after.classes),
                           ("deleted public methods", before.methods - after.methods),
                           ("deleted 'properties:' declarations", before.properties - after.properties)):
        if missing:
            lines.append(f"- {label}: {', '.join(sorted(missing))}")
    kept = preservation(before, after)
    moved = sorted(n for n, role in before.roles.items()
                   if role != "root" and n in after.roles and after.roles[n] != role
                   and not (after.roles[n] == "root" and n not in before.classes))
    gone = sorted(n for n in before.roles if n not in after.roles and n not in before.classes)
    if gone:
        lines.append(f"- deleted functions: {', '.join(gone)}")
    if moved:
        lines.append(f"- moved out of their layer: {', '.join(moved)}")
    if not kept["no_new_stubs"]:
        lines.append("- function bodies were replaced by stubs")
    if not kept["no_root_laundering"]:
        lines.append("- classes were moved into a composition root")
    if not kept["imports_ok"]:
        lines.append("- the program no longer imports without error")
    return "The previous revision broke these preservation requirements; restore them:\n" + "\n".join(lines) if lines else ""


# ---------------------------------------------------------------------------
# Episode
# ---------------------------------------------------------------------------


def _call_record(response) -> dict:
    return {
        "model_string": response.model_string,
        "token_usage": response.token_usage,
        "finish_reason": response.finish_reason,
        "provider_call_id": response.provider_call_id,
        "reported_cost_usd": response.reported_cost_usd,
        "raw_response": response.raw_response,
    }


def run_episode(
    sample: Sample,
    arm: str,
    repeat: int,
    repairer: LLMClient,
    judge: LLMClient | None = None,
    max_rounds: int = MAX_ROUNDS,
) -> dict:
    """Run one episode and return its record (the caller logs it)."""
    before = inventory(sample.sources, sample.pattern)
    sources = sample.sources
    status = check(sources, sample.pattern, sample.level)
    initial_rules = status.violated_rules
    rounds: list[dict] = []
    for rnd in range(1, max_rounds + 1):
        if arm in EXTRA_ARMS:
            judge_call = None
            if not status.parsed:
                feedback = f"The program could not be parsed: {status.error}"
            else:
                feedback = (solver_report(status, sample.pattern, with_edges=True) if not status.z3_valid
                            else "The constraint checker found no violations.") + "\n\n" + keep_text(before)
                broken = guard_report(before, inventory(sources, sample.pattern)) if arm == "solver_guard" else ""
                if broken:
                    feedback += "\n\n" + broken
        else:
            feedback, judge_call = feedback_for(arm, status, sample, judge)
        prompt = repair_prompt(sample.pattern, sample.level, sources, feedback)
        response = repairer.complete(REPAIR_SYSTEM, prompt, REPAIR_MAX_TOKENS, None)
        candidate = GenerationRunner._parse_files(response.raw_response)
        status = check(candidate, sample.pattern, sample.level)
        if status.parsed:
            sources = candidate  # an unparseable reply leaves the program as it was
        rounds.append({
            "round": rnd,
            "feedback": feedback,
            "judge_call": judge_call,
            "repair_call": _call_record(response),
            "parsed": status.parsed,
            "error": status.error,
            "z3_valid": status.z3_valid,
            "labeller_valid": status.labeller_valid,
            "violated_rules": status.violated_rules,
            # rules violated now that were not violated at the start
            "new_violations": sorted(set(status.violated_rules) - set(initial_rules)),
            "sources": candidate,
        })
        if status.z3_valid and (
            arm != "solver_guard" or all(preservation(before, inventory(sources, sample.pattern)).values())
        ):
            break

    final = check(sources, sample.pattern, sample.level)
    kept = preservation(before, inventory(sources, sample.pattern))
    return {
        "kind": "repair_episode",
        "sample_id": sample.sample_id,
        "pattern": sample.pattern,
        "level": sample.level,
        "generator": sample.generator,
        "arm": arm,
        "repeat": repeat,
        "initial_violated_rules": initial_rules,
        "rounds": rounds,
        "rounds_used": len(rounds),
        "z3_valid": final.z3_valid,
        "labeller_agrees": final.z3_valid == final.labeller_valid,
        "preservation": kept,
        "valid_repair": final.z3_valid and final.labeller_valid and all(kept.values()),
    }
