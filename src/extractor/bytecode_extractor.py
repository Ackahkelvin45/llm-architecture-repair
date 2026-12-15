"""Bytecode Dependency Extractor: an independent second implementation.

The AST extractor is the study's measurement instrument, and both the
ground-truth labeller and the Symbolic Guardrail read the graph it
produces. Their agreement therefore validates the RULE LOGIC and says
nothing about whether the graph itself is right: a mis-extracted edge
would be mislabelled identically by both.

This module closes that gap the same way section 3.3 closed the rule-logic
gap, by building the graph a second time through a different mechanism and
treating every disagreement as a diagnostic event. Where the AST extractor
walks the syntax tree, this one reads what the compiler produced:

- imports come from IMPORT_NAME opcodes, with the import level and
  fromlist recovered from the two constants CPython pushes before them;
- class docstrings come from the constant loaded into ``__doc__`` inside
  each class-body code object;
- coupling comes from the global and attribute names each class's code
  objects actually reference.

Nothing is shared with ``ast_extractor`` but the graph dataclasses, which
are inert containers, and the role vocabulary in ``rules.spec``, which is
the specification both implementations are meant to satisfy. That is the
same sharing the labeller and the Z3 encoding already have.

The two mechanisms are not expected to agree everywhere, and the places
they cannot are documented rather than engineered away. A function
signature annotation is evaluated when the ``def`` runs, so it reaches the
bytecode, unless the SAMPLE itself enables ``from __future__ import
annotations``, in which case the compiler stores it as a string and no
load occurs. A variable annotation inside a function body is never
evaluated under any setting. Coupling counts can therefore fall below the
AST count on samples that use either construct, which is why the
comparison script reports agreement on the label-relevant question (does
any class exceed the threshold) beside exact agreement.

One defect in this module's own history is recorded here because it
shaped an earlier version of the verification report. ``compile()``
inherits the calling module's ``__future__`` flags unless told not to,
and this module enables ``annotations``. Until ``dont_inherit=True`` was
passed, every sample was compiled as if it had that import, which erased
annotation loads across the whole benchmark and made signature-annotated
dependencies invisible to this extractor. The Level 3 coupling pilot
exposed it: the two extractors disagreed on whether larger programs
breached the threshold, and the disagreement traced to this flag rather
than to the programs.
"""

from __future__ import annotations

import dis
import re
from pathlib import PurePosixPath
from types import CodeType

from extractor.ast_extractor import DependencyGraph, ModuleNode
from rules.spec import ROLES_BY_PATTERN


# ---------------------------------------------------------------------------
# Role resolution, implemented as a regular expression over the role
# vocabulary rather than by the string-method chain the AST extractor uses.
# ---------------------------------------------------------------------------


class RegexRoleResolver:
    """Resolve a path component to an architectural role.

    A role matches a component when it is the whole component or one of its
    underscore-separated words, which is what the naming convention in the
    generation prompt asks for.
    """

    def __init__(self, pattern: str) -> None:
        self.roles = ROLES_BY_PATTERN[pattern]
        self._patterns = {
            role: re.compile(rf"(?:^|_){re.escape(role)}(?:_|$)")
            for role in self.roles
        }

    def component_role(self, component: str) -> str | None:
        normalised = component.lower().replace("-", "_")
        for role, expr in self._patterns.items():
            if expr.search(normalised):
                return role
        return None

    def path_role(self, file_path: str) -> str | None:
        """The file's own name declares its role; directories are fallback."""
        parts = [p for p in PurePosixPath(file_path).parts if p not in (".", "..")]
        if not parts:
            return None
        stem = parts[-1][:-3] if parts[-1].endswith(".py") else parts[-1]
        role = self.component_role(stem)
        if role is not None:
            return role
        for part in reversed(parts[:-1]):
            role = self.component_role(part)
            if role is not None:
                return role
        return None

    def dotted_role(self, dotted: str) -> str | None:
        for part in reversed([p for p in dotted.split(".") if p]):
            role = self.component_role(part)
            if role is not None:
                return role
        return None


# ---------------------------------------------------------------------------
# Bytecode walking
# ---------------------------------------------------------------------------


def _code_objects(code: CodeType):
    """Yield a code object and every code object nested inside it."""
    yield code
    for const in code.co_consts:
        if isinstance(const, CodeType):
            yield from _code_objects(const)


def _is_class_body(code: CodeType) -> bool:
    """A class body is the only code object that stores ``__qualname__``."""
    return any(
        instruction.opname == "STORE_NAME" and instruction.argval == "__qualname__"
        for instruction in dis.get_instructions(code)
    )


def _class_docstring(code: CodeType) -> str:
    """The constant loaded into ``__doc__`` inside a class body."""
    instructions = list(dis.get_instructions(code))
    for index, instruction in enumerate(instructions):
        if instruction.opname == "STORE_NAME" and instruction.argval == "__doc__":
            for back in range(index - 1, max(-1, index - 4), -1):
                candidate = instructions[back]
                if candidate.opname == "LOAD_CONST" and isinstance(candidate.argval, str):
                    return candidate.argval
    return ""


def _imports(code: CodeType) -> list[tuple[str, int, tuple]]:
    """Every import as (module, level, fromlist), from IMPORT_NAME opcodes.

    CPython pushes the level and the fromlist as constants immediately
    before IMPORT_NAME, so both are recoverable without parsing anything.
    """
    found: list[tuple[str, int, tuple]] = []
    for block in _code_objects(code):
        instructions = list(dis.get_instructions(block))
        for index, instruction in enumerate(instructions):
            if instruction.opname != "IMPORT_NAME":
                continue
            level = 0
            fromlist: tuple = ()
            if index >= 2 and instructions[index - 2].opname == "LOAD_CONST":
                raw = instructions[index - 2].argval
                level = raw if isinstance(raw, int) else 0
            if index >= 1 and instructions[index - 1].opname == "LOAD_CONST":
                raw = instructions[index - 1].argval
                fromlist = raw if isinstance(raw, tuple) else ()
            found.append((instruction.argval or "", level, fromlist))
    return found


def _referenced_names(code: CodeType) -> set[str]:
    """Names a class's own code and its methods load or access."""
    names: set[str] = set()
    for block in _code_objects(code):
        for instruction in dis.get_instructions(block):
            if instruction.opname in (
                "LOAD_GLOBAL",
                "LOAD_NAME",
                "LOAD_ATTR",
                "LOAD_METHOD",
                "IMPORT_FROM",
            ) and isinstance(instruction.argval, str):
                names.add(instruction.argval)
    return names


# ---------------------------------------------------------------------------
# Extractor
# ---------------------------------------------------------------------------


class BytecodeDependencyExtractor:
    """Builds the same DependencyGraph shape from compiled bytecode."""

    def __init__(self, pattern: str) -> None:
        self.pattern = pattern
        self.resolver = RegexRoleResolver(pattern)

    @staticmethod
    def module_name(path: str) -> str:
        return ".".join(PurePosixPath(path).with_suffix("").parts)

    def extract(self, sources: dict[str, str]) -> DependencyGraph:
        graph = DependencyGraph(pattern=self.pattern)
        compiled: list[tuple[str, str, CodeType]] = []
        class_bodies: dict[str, CodeType] = {}

        # pass 1: compile every module, register it, and collect its classes
        for path, source in sources.items():
            name = self.module_name(path)
            role = self.resolver.path_role(path)
            graph.modules[name] = ModuleNode(name=name, role=role)
            if role is None:
                graph.unresolved.append(f"module:{path}")
            # dont_inherit=True is load-bearing. compile() otherwise applies the
            # CALLER's __future__ flags to the sample, and this module enables
            # ``annotations``, which turns every annotation into a string and
            # erases the name loads that annotations otherwise produce. The
            # sample must be compiled as itself, under its own future imports.
            code = compile(source, path, "exec", dont_inherit=True)
            compiled.append((path, name, code))
            for block in _code_objects(code):
                if not _is_class_body(block):
                    continue
                class_name = block.co_name
                class_bodies[class_name] = block
                graph.class_module[class_name] = name
                self._record_properties(block, name, graph)

        # pass 2: imports, now that every module is known
        for path, name, code in compiled:
            for target, level, fromlist in _imports(code):
                for resolved in self._targets(target, level, fromlist):
                    other = self._resolve(graph, resolved, level, path)
                    if other is None:
                        graph.unresolved.append(f"{path}:import:{resolved}")
                        continue
                    if other == name:
                        continue
                    graph.edges[(name, other)] = graph.edges.get((name, other), 0) + 1

        graph.cbo = self._coupling(class_bodies)
        return graph

    @staticmethod
    def _targets(module: str, level: int, fromlist: tuple) -> list[str]:
        """``from . import store`` names its targets in the fromlist."""
        if not module and level > 0 and fromlist:
            return [str(name) for name in fromlist]
        return [module] if module else []

    def _resolve(
        self, graph: DependencyGraph, target: str, level: int, path: str
    ) -> str | None:
        """Map an import target onto a module of this sample."""
        if level > 0:
            package = list(PurePosixPath(path).with_suffix("").parts)[:-1]
            if level > 1:
                package = package[: len(package) - (level - 1)]
            candidate = ".".join(package + target.split(".")) if target else ".".join(package)
        else:
            candidate = target
        if candidate in graph.modules:
            return candidate
        # a bare name may address a module sitting inside a package
        tail = candidate.split(".")[-1]
        for name in graph.modules:
            if name.split(".")[-1] == tail and name != self.module_name(path):
                return name
        role = self.resolver.dotted_role(target)
        if role is None:
            return None
        for name, node in graph.modules.items():
            if node.role == role and name != self.module_name(path):
                return name
        return None

    def _record_properties(
        self, class_body: CodeType, module_name: str, graph: DependencyGraph
    ) -> None:
        docstring = _class_docstring(class_body)
        node = graph.modules.get(module_name)
        if node is None:
            return
        for line in docstring.lower().splitlines():
            stripped = line.strip()
            if not stripped.startswith("properties:"):
                continue
            declared = stripped[len("properties:"):]
            node.properties.update(
                token.strip() for token in declared.split(",") if token.strip()
            )

    @staticmethod
    def _coupling(class_bodies: dict[str, CodeType]) -> dict[str, int]:
        """Distinct other classes each class refers to, from loaded names.

        Inheritance is excluded for free here, which is worth noting as a
        point of difference: a base class is loaded in the enclosing module
        scope and handed to the class-construction call, so it never
        appears among the names the class body itself references. The AST
        extractor has to detect and skip base names explicitly; this
        mechanism cannot see them in the first place.
        """
        known = set(class_bodies)
        coupling: dict[str, int] = {}
        for name, body in class_bodies.items():
            referenced = _referenced_names(body)
            coupling[name] = len((referenced & known) - {name})
        return coupling
