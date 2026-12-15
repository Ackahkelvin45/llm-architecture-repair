"""Definition-level dependency graph: which top-level class/function in one
module uses which top-level definition in a sibling module.

Finer than the module-level extractor: a forbidden module edge is traced to
the definitions that need it, which is what the planner moves or inverts.

Limits (documented, not fixed): references resolved only through
``import m`` / ``from m import x`` / aliases, as ``Name`` or ``m.attr``;
attribute chains through instances (``self.repo.save``) are invisible;
dynamic imports and star imports are not handled. Imports that no
definition uses produce no reference, so an unused import is DROPPED
implicitly by this view rather than by a separate pass.
"""

from __future__ import annotations

import ast
from collections import defaultdict

from extractor.ast_extractor import ASTDependencyExtractor

Def = tuple[str, str]  # (module, name); name "<module>" = module-scope code

modname = ASTDependencyExtractor._module_name


def def_graph(sources: dict[str, str]) -> tuple[dict[Def, str], dict[Def, set[Def]]]:
    """Return (defs, refs). defs[(module, name)] = "class" | "function" |
    "module-scope"; refs[src_def] = {tgt_def, ...}, including references to
    top-level definitions of the SAME module: a MOVE turns those into module
    edges, so the planner's predicted graph must know them."""
    mods = {modname(p): ast.parse(s) for p, s in sources.items()}
    defs: dict[Def, str] = {}
    for m, tree in mods.items():
        for n in tree.body:
            if isinstance(n, ast.ClassDef):
                defs[(m, n.name)] = "class"
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defs[(m, n.name)] = "function"
    top = defaultdict(set)
    for (m, d) in defs:
        top[m].add(d)
    refs: dict[Def, set[Def]] = defaultdict(set)
    for m, tree in mods.items():
        bind: dict[str, tuple[str, str | None]] = {}  # alias -> (module, name|None)
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name in mods:
                        bind[a.asname or a.name] = (a.name, None)
            elif isinstance(n, ast.ImportFrom) and n.module in mods and n.module != m:
                for a in n.names:
                    bind[a.asname or a.name] = (n.module, a.name)

        def uses(node) -> set[Def]:
            out: set[Def] = set()
            for c in ast.walk(node):
                if isinstance(c, ast.Name) and c.id in bind:
                    tm, tn = bind[c.id]
                    if tn is not None:
                        out.add((tm, tn))
                elif isinstance(c, ast.Name) and c.id in top[m]:
                    out.add((m, c.id))
                elif isinstance(c, ast.Attribute) and isinstance(c.value, ast.Name) and c.value.id in bind:
                    tm, tn = bind[c.value.id]
                    if tn is None:
                        out.add((tm, c.attr))
            return out

        for n in tree.body:
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                refs[(m, n.name)] |= uses(n) - {(m, n.name)}
            elif not isinstance(n, (ast.Import, ast.ImportFrom)):
                refs[(m, "<module>")] |= uses(n)
    refs = {k: v for k, v in refs.items() if v}
    for k in refs:
        if k[1] == "<module>":
            defs[k] = "module-scope"
    return defs, refs


def class_props(sources: dict[str, str]) -> dict[Def, set[str]]:
    """class -> properties declared in its docstring (extractor convention)."""
    out: dict[Def, set[str]] = {}
    for p, s in sources.items():
        for n in ast.parse(s).body:
            if isinstance(n, ast.ClassDef):
                for line in (ast.get_docstring(n) or "").lower().splitlines():
                    line = line.strip()
                    if line.startswith("properties:"):
                        out[(modname(p), n.name)] = {x.strip() for x in line[11:].split(",") if x.strip()}
    return out
