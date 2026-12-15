"""AST Dependency Extractor.

Built on Python's standard-library ``ast`` module. Resolves import
statements (including aliased and relative imports) and constructs a
directed dependency graph at MODULE granularity, with architectural roles
as module attributes.

Module granularity is deliberate: Level 2 conditional rules fire only for
ELEMENTS carrying a stated property, so properties and edges are recorded
per module. Role-level aggregation would let a rule fire when one class in
a role carries the property and a different class in the role holds the
edge — a coarsening invisible to differential testing because both
implementations share the graph.

This module is the shared measurement instrument: both the ground-truth
labeller and the Symbolic Guardrail consume the graph it produces. Rule
logic lives elsewhere (labeller: imperative; guardrail: declarative Z3).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from rules.spec import ROLES_BY_PATTERN


@dataclass
class ModuleNode:
    """One module in the dependency graph."""

    name: str
    role: str | None
    properties: set[str] = field(default_factory=set)


@dataclass
class DependencyGraph:
    """Directed dependency graph over MODULES, with roles and properties."""

    pattern: str
    # modules[module_name] = ModuleNode (role + declared properties)
    modules: dict[str, ModuleNode] = field(default_factory=dict)
    # edges[(source_module, target_module)] = number of import statements
    edges: dict[tuple[str, str], int] = field(default_factory=dict)
    # cbo[class_name] = number of distinct classes it is coupled to
    cbo: dict[str, int] = field(default_factory=dict)
    # class -> owning module, for role lookups at class granularity
    class_module: dict[str, str] = field(default_factory=dict)
    # unresolved imports/modules, kept for the audit log
    unresolved: list[str] = field(default_factory=list)

    def has_edge(self, source_module: str, target_module: str) -> bool:
        return (source_module, target_module) in self.edges

    def module_role(self, module_name: str) -> str | None:
        node = self.modules.get(module_name)
        return node.role if node else None

    def module_properties(self, module_name: str) -> set[str]:
        node = self.modules.get(module_name)
        return node.properties if node else set()


class RoleResolver:
    """Maps module paths to architectural roles by naming convention.

    Resolution is PATH-AWARE: every part of the module path is examined
    (``app/presentation/routes.py`` resolves via the ``presentation``
    directory part), then the stem. Import targets are resolved against
    the same convention, dotted-path aware.
    """

    def __init__(self, pattern: str) -> None:
        self.pattern = pattern
        self.roles = ROLES_BY_PATTERN[pattern]

    def _match(self, name: str) -> str | None:
        name = name.lower().replace("-", "_")
        for role in self.roles:
            if name == role or name.startswith(f"{role}_") or name.endswith(f"_{role}") or f"_{role}_" in name:
                return role
        return None

    def resolve_path(self, file_path: str) -> str | None:
        """Resolve a file path (``app/presentation/routes.py``) to a role.

        The stem is examined FIRST: a role-prefixed filename
        (``presentation/infrastructure_store.py`` -> infrastructure) is the
        element's own declaration and outranks its package context. The
        directory parts are the fallback for generically named files.
        """
        parts = [p for p in PurePosixPath(file_path).parts if p not in (".", "..")]
        if not parts:
            return None
        stem_role = self._match(Path(parts[-1]).stem)
        if stem_role:
            return stem_role
        for part in reversed(parts[:-1]):
            role = self._match(part)
            if role:
                return role
        return None

    def resolve_import(self, import_target: str, relative_level: int, source_path: str) -> str | None:
        """Resolve an import target to a role.

        ``relative_level`` is the number of leading dots (0 = absolute).
        Relative targets are resolved against the source module's own path
        parts before falling back to the naming convention.
        """
        if relative_level > 0:
            source_parts = [p for p in PurePosixPath(source_path).parts[:-1]]
            # drop up to relative_level-1 package levels for dotted relative
            # imports (``from ..database import x``)
            drop = max(0, relative_level - 1)
            base = source_parts[: len(source_parts) - drop] if drop else source_parts
            if import_target:
                base = base + import_target.split(".")
            for part in reversed(base):
                role = self._match(part)
                if role:
                    return role
            return None
        # absolute: examine every dotted component, last first
        for part in reversed(import_target.split(".")):
            role = self._match(part)
            if role:
                return role
        return None


class ASTDependencyExtractor:
    """Extracts a DependencyGraph from a sample's source files."""

    def __init__(self, pattern: str, count_interfaces: bool = True) -> None:
        # count_interfaces=False is the RQ4 (dependency-inversion) reading of
        # CBO; the default keeps RQ1-RQ3 values byte-identical (see _compute_cbo)
        self.count_interfaces = count_interfaces
        self.pattern = pattern
        self.resolver = RoleResolver(pattern)

    def extract(self, sources: dict[str, str]) -> DependencyGraph:
        """Extract the graph from ``sources`` (path -> source text).

        Two passes: first register every module (so imports resolve to
        targets regardless of file processing order), then record imports.
        """
        graph = DependencyGraph(pattern=self.pattern)
        class_sources: dict[str, ast.ClassDef] = {}
        trees: list[tuple[str, str, ast.Module]] = []

        # pass 1: register modules and collect classes
        for path, source in sources.items():
            role = self.resolver.resolve_path(path)
            module_name = self._module_name(path)
            graph.modules[module_name] = ModuleNode(name=module_name, role=role)
            if role is None:
                graph.unresolved.append(f"module:{path}")
            tree = ast.parse(source)
            trees.append((path, module_name, tree))
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_sources[node.name] = node
                    graph.class_module[node.name] = module_name
                    self._record_properties(node, module_name, graph)

        # pass 2: imports, against the fully registered module set
        for path, module_name, tree in trees:
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    self._record_import(node, module_name, graph, path)

        graph.cbo = self._compute_cbo(class_sources)
        return graph

    @staticmethod
    def _module_name(path: str) -> str:
        parts = PurePosixPath(path).with_suffix("").parts
        return ".".join(parts)

    # -- imports ------------------------------------------------------------

    def _record_import(
        self,
        node: ast.Import | ast.ImportFrom,
        source_module: str,
        graph: DependencyGraph,
        path: str,
    ) -> None:
        if isinstance(node, ast.Import):
            targets = [(alias.name, 0) for alias in node.names]
        else:
            relative = node.level or 0
            if node.module:
                targets = [(node.module, relative)]
            elif relative > 0:
                # ``from . import x`` / ``from .. import x.y``: the imported
                # NAMES are the targets, resolved against the source package.
                targets = [(alias.name, relative) for alias in node.names]
            else:
                targets = []
        for target, relative_level in targets:
            target_module = self._resolve_target_module(graph, target, relative_level, path)
            if target_module is None:
                graph.unresolved.append(f"{path}:import:{target}")
                continue
            if target_module == source_module:
                continue
            graph.edges[(source_module, target_module)] = (
                graph.edges.get((source_module, target_module), 0) + 1
            )

    def _resolve_target_module(
        self,
        graph: DependencyGraph,
        target: str,
        relative_level: int,
        path: str,
    ) -> str | None:
        """Resolve an import target to a concrete module in the graph.

        1. Try the dotted module name directly (relative targets are joined
           with the source package first).
        2. Fall back to role matching: the first module whose role matches
           the resolved role AND is not the source module.
        """
        if relative_level > 0:
            source_parts = [p for p in PurePosixPath(path).with_suffix("").parts]
            drop = max(0, relative_level - 1)
            base = source_parts[: len(source_parts) - drop] if drop else source_parts[:-1]
            candidate = ".".join(base + target.split(".")) if target else ".".join(base)
        else:
            candidate = target
        if candidate in graph.modules:
            return candidate
        # role fallback
        target_role = self.resolver.resolve_import(target, relative_level, path)
        if target_role is None:
            return None
        for name, node in graph.modules.items():
            if node.role == target_role and name != self._module_name(path):
                return name
        return None

    def _module_for_role(self, graph: DependencyGraph, role: str) -> str | None:
        for name, node in graph.modules.items():
            if node.role == role:
                return name
        return None

    # -- properties (Level 2) -------------------------------------------------

    def _record_properties(
        self,
        node: ast.ClassDef,
        module_name: str,
        graph: DependencyGraph,
    ) -> None:
        """Class docstrings declare properties, e.g. ``properties: transactional``.

        The generation prompt instructs the model to declare element
        properties in this fixed format; intake validation regenerates
        non-conforming samples and counts them in the exclusion log.
        """
        doc = ast.get_docstring(node) or ""
        for line in doc.lower().splitlines():
            line = line.strip()
            if line.startswith("properties:"):
                declared = {p.strip() for p in line[len("properties:"):].split(",")}
                node_ref = graph.modules.get(module_name)
                if node_ref is not None:
                    node_ref.properties.update(p for p in declared if p)

    # -- CBO (Level 3) ---------------------------------------------------------

    def _compute_cbo(self, class_sources: dict[str, ast.ClassDef]) -> dict[str, int]:
        """Coupling Between Object classes: distinct other classes referenced.

        Counts USAGE dependencies per the study's Chapter 2 definition: the
        efferent (outgoing) component only — type annotations, constructor
        instantiations, and module-qualified references
        (``domain_models.Order()`` couples the user to ``Order``). Inheritance
        is EXCLUDED per the Chapter 2 wording; the static-approximation
        limits (duck-typed attribute chains invisible) are documented in
        section 3.3.

        With ``count_interfaces=False`` (RQ4, added 2026-10-31) a target
        class whose bases include ``Protocol``/``typing.Protocol``,
        ``ABC``/``abc.ABC`` or ``metaclass=ABCMeta`` is not counted:
        depending on an abstraction is the point of dependency inversion
        (Martin's DIP), not coupling to a concrete class. The frozen
        benchmark declares 246 such interfaces (ABC repository ports), so
        the raw CBO of 133/1591 classes drops under this reading, but no
        class crosses N=9 or N=14 (max 9 -> 7): RQ1-RQ3 verdicts are
        unchanged, and the default keeps their raw values identical too
        (pinned by tests/test_cbo_interfaces.py).
        """
        all_classes = {n for n, node in class_sources.items()
                       if self.count_interfaces or not self._is_interface(node)}
        cbo: dict[str, int] = {}
        for name, node in class_sources.items():
            coupled: set[str] = set()
            for child in ast.walk(node):
                # skip the ClassDef's own bases (inheritance excluded)
                if isinstance(child, ast.Attribute):
                    base = child.value
                    if isinstance(base, ast.Name) and base.id in all_classes and base.id != name:
                        coupled.add(base.id)
                    elif isinstance(base, ast.Attribute):
                        # module-qualified: domain_models.Order -> Order
                        leaf = child.attr
                        if leaf in all_classes and leaf != name:
                            coupled.add(leaf)
                elif isinstance(child, ast.Name) and child.id in all_classes and child.id != name:
                    # exclude base-class names: they appear as bare Names in
                    # the ClassDef bases tuple
                    if not self._is_base_class(child, node):
                        coupled.add(child.id)
            cbo[name] = len(coupled)
        return cbo

    @staticmethod
    def _is_interface(node: ast.ClassDef) -> bool:
        names = {ast.unparse(b) for b in node.bases}
        names |= {ast.unparse(k.value) for k in node.keywords if k.arg == "metaclass"}
        return bool(names & {"Protocol", "typing.Protocol", "ABC", "abc.ABC", "ABCMeta", "abc.ABCMeta"})

    @staticmethod
    def _is_base_class(name_node: ast.Name, class_node: ast.ClassDef) -> bool:
        for base in class_node.bases:
            if isinstance(base, ast.Name) and base.id == name_node.id:
                return True
        return False