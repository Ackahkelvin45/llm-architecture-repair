"""Plan executor (RQ4): turns a planner Plan into code, deterministically.

MOVE    rope ``MoveGlobal`` (imports rewritten at every call site). A move
        into a fresh composition root can leave the source module importing
        the root (for its ``main()`` / ``__main__`` block) while the root
        imports it: a circular import. The import is then pushed into the
        function bodies that use it, which resolves at call time.
INVERT  a deterministic dependency-inversion template, no LLM. Supported
        shapes for a reference from class C (module S) to class D (module T):
          - D used only in annotations inside C  -> annotations renamed to a
            ``{D}Port`` Protocol declared in S;
          - ``x = D(<constants>)`` / ``self.x = D(<constants>)`` in
            ``C.__init__``  -> keyword-only parameter ``x: {D}Port``; every
            construction site of C passes ``x=D(<constants>)``, which is
            legal only where that site may import T (a root, or an allowed
            layer); otherwise the INVERT is recorded as failed (the
            LLM-fallback workload, measured, not performed here).
        Any other shape (inheritance, isinstance, construction mid-method,
        raise D(...)) is recorded as failed and leaves the sources untouched.
        Port members are declared as ``Callable``/``Any`` attributes, which
        is valid Protocol syntax and adds no stub method bodies.

v2 (``execute(..., v2=True)``, 2027-01-01, after the B3 freeze; v1 stays the
default so the thesis and B3 numbers reproduce). mypy showed v1 ports rarely
type-check: a writable ``m: Callable`` member is not satisfied by a method,
and renaming D to the port in C's signatures breaks every subclass that
overrides them with D (Liskov). v2 declares every member as a read-only
property, mirrors D's whole public surface (methods, properties, fields),
and renames D to the port in the overriding signatures of C's subclasses.

Fidelity: the role-level edges of the executed program must equal those
the plan predicted, ignoring edges that leave a composition root (wiring a
concrete D in the root is the sanctioned consequence of INVERT and is not
in the planner's graph), and the checker must pass.

Text edits are made on exact AST spans so comments, docstrings and the
``properties:`` declarations the labeller reads survive.
"""

from __future__ import annotations

import ast
import os
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from repair.defgraph import Def, class_props, def_graph, modname
from repair.loop import Status, _is_root, check, inventory, preservation, rules_for
from repair.planner import Plan, predicted_graph

CONST = (ast.Constant,)


INVERT_STATS: list[tuple[int, int]] = []  # measurement hook for docs/rq4 inversion-quality table


@dataclass
class ExecResult:
    sources: dict[str, str]
    applied: list[str] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)  # (op, reason)
    fidelity: bool = False
    valid: bool = False
    preservation: dict[str, bool] = field(default_factory=dict)
    log: str = ""


# ---------------------------------------------------------------------------
# text-span helpers
# ---------------------------------------------------------------------------


class _Text:
    """One module's text with byte-accurate AST spans and deferred edits."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.tree = ast.parse(text)
        self._starts = [0]
        for line in text.encode().splitlines(keepends=True):
            self._starts.append(self._starts[-1] + len(line))
        self.edits: list[tuple[int, int, str]] = []

    def off(self, lineno: int, col: int) -> int:  # byte offsets -> str offsets
        b = self._starts[lineno - 1] + col
        return len(self.text.encode()[:b].decode())

    def span(self, node) -> tuple[int, int]:
        return self.off(node.lineno, node.col_offset), self.off(node.end_lineno, node.end_col_offset)

    def line_span(self, node) -> tuple[int, int]:
        """Whole lines of the node (statement deletion / replacement)."""
        start = self.off(node.lineno, 0)
        end = self.off(node.end_lineno, node.end_col_offset)
        nl = self.text.find("\n", end)
        return start, (len(self.text) if nl < 0 else nl + 1)

    def replace(self, node, new: str) -> None:
        self.edits.append((*self.span(node), new))

    def apply(self) -> str:
        for s, e, new in sorted(self.edits, reverse=True):
            self.text = self.text[:s] + new + self.text[e:]
        self.__init__(self.text)  # re-parse and rebuild line offsets (they were stale after edits)
        return self.text


def _bindings(tree: ast.Module) -> dict[str, tuple[str, str | None]]:
    """alias -> (module, name|None) for intra-program imports (defgraph's rule)."""
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                out[a.asname or a.name] = (a.name, None)
        elif isinstance(n, ast.ImportFrom) and n.module:
            for a in n.names:
                out[a.asname or a.name] = (n.module, a.name)
    return out


def _refs_to(node, module: str, name: str, bind) -> list[ast.AST]:
    """Name/Attribute nodes under ``node`` that denote module.name."""
    hits = []
    for c in ast.walk(node):
        if isinstance(c, ast.Name) and bind.get(c.id) == (module, name):
            hits.append(c)
        elif (isinstance(c, ast.Attribute) and isinstance(c.value, ast.Name)
              and bind.get(c.value.id) == (module, None) and c.attr == name):
            hits.append(c)
    return hits


def _insert_after_imports(t: _Text, line: str) -> None:
    last = 0
    for n in t.tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            last = n.end_lineno
        elif not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)):
            break
    at = t.off(last + 1, 0) if last else (t.off(t.tree.body[0].end_lineno + 1, 0)
                                         if t.tree.body and isinstance(t.tree.body[0], ast.Expr) else 0)
    t.edits.append((at, at, line + "\n"))


def _ensure_import(t: _Text, module: str, names: list[str]) -> None:
    bind = _bindings(t.tree)
    missing = [n for n in names if bind.get(n) != (module, n)]
    if missing:
        _insert_after_imports(t, f"from {module} import {', '.join(missing)}")


# ---------------------------------------------------------------------------
# MOVE (rope)
# ---------------------------------------------------------------------------


def _path(module: str) -> str:
    return module.replace(".", "/") + ".py"


def _rope_moves(sources: dict[str, str], moves: list[tuple[Def, str, str]], log: list[str]) -> dict[str, str]:
    from rope.base.project import Project
    from rope.refactor.move import create_move

    with tempfile.TemporaryDirectory() as tmp:
        for p, code in sources.items():
            Path(tmp, p).parent.mkdir(parents=True, exist_ok=True)
            Path(tmp, p).write_text(code, encoding="utf-8")
        proj = Project(tmp, ropefolder=None)
        try:
            for (mod, name), src, dst in moves:
                res = proj.get_resource(_path(src))
                text = res.read()
                m = __import__("re").search(rf"^(?:async\s+)?(?:def|class)\s+{name}\b", text, flags=__import__("re").M)
                if m is None:
                    log.append(f"MOVE {mod}:{name}: definition not found")
                    continue
                offset = m.end() - len(name)
                dest = proj.get_file(_path(dst))
                if not dest.exists():
                    dest.create()
                proj.do(create_move(proj, res, offset).get_changes(dest))
                log.append(f"MOVE {mod}:{name} -> {dst}")
        finally:
            proj.close()
        return {str(p.relative_to(tmp)): p.read_text(encoding="utf-8")
                for p in sorted(Path(tmp).rglob("*.py"))}


def _break_root_import_cycles(sources: dict[str, str], roots: set[str], log: list[str]) -> None:
    """A move into a root R leaves S importing R at module level while R
    imports S: a circular import. When every use of R in S sits inside a
    function body or the ``__main__`` block, push the import into those
    bodies (a local import is resolved at call time, after both modules
    exist). The extractor still counts a local import, so the architecture
    the planner predicted is unchanged."""
    for sp, scode in list(sources.items()):
        s = modname(sp)
        tree = ast.parse(scode)
        parent = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
        for n in tree.body:
            if not isinstance(n, (ast.Import, ast.ImportFrom)):
                continue
            r = n.module if isinstance(n, ast.ImportFrom) else n.names[0].name
            if r not in roots or r == s or len(n.names) != 1:
                continue
            alias = n.names[0].asname or (n.names[0].name if isinstance(n, ast.ImportFrom) else r)
            homes = set()
            for c in ast.walk(tree):
                if not (isinstance(c, ast.Name) and c.id == alias):
                    continue
                h = c
                while h in parent and not isinstance(h, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    h = parent[h]
                    if h in tree.body and isinstance(h, ast.If) and "__main__" in ast.unparse(h.test):
                        break
                if isinstance(h, (ast.FunctionDef, ast.AsyncFunctionDef, ast.If)):
                    homes.add(h)
                else:
                    homes = None
                    break
            if not homes:
                continue
            t = _Text(scode)
            t.edits.append((*t.line_span(n), ""))
            for h in homes:
                first = h.body[0]
                doc = isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str)
                at = t.line_span(first)[1] if doc else t.off(first.lineno, 0)
                t.edits.append((at, at, " " * first.col_offset + ast.unparse(n) + "\n"))
            sources[sp] = scode = t.apply()
            log.append(f"localised import of {r} inside {len(homes)} body/bodies of {s}")


# ---------------------------------------------------------------------------
# INVERT (template)
# ---------------------------------------------------------------------------


def _snake(name: str) -> str:
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", name).lower()


def _add_builder(sources, root_mod, s_mod, c_name, builder, t_mod, d_name, var, ctor) -> None:
    """Create or extend ``build_<c>`` in the composition root: the one place
    that may construct the concrete D and hand it to C."""
    rp = _path(root_mod)
    if rp not in sources:
        sources[rp] = f'"""Composition root for the {root_mod.split("_")[0]} layer: wires concrete dependencies."""\n'
    t = _Text(sources[rp])
    fn = next((n for n in t.tree.body if isinstance(n, ast.FunctionDef) and n.name == builder), None)
    if fn is None:
        t.text = t.text.rstrip("\n") + (f"\n\n\ndef {builder}(*args, **kwargs):\n"
                                       f'    """Build {c_name} with its concrete dependencies."""\n'
                                       f"    return {c_name}(*args, {var}={ctor}, **kwargs)\n")
        t = _Text(t.text)
    else:
        ret = next(n for n in fn.body if isinstance(n, ast.Return))
        head = t.text[:t.span(ret.value)[1] - 1].rstrip()
        at = head.rfind("**kwargs")
        t.edits.append((at, at, f"{var}={ctor}, "))
        t.apply()
    _ensure_import(t, s_mod, [c_name])
    t.apply()
    _ensure_import(t, t_mod, [d_name])
    t.apply()
    sources[rp] = t.text


def _port_name(tree: ast.Module, d_name: str) -> str:
    taken = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
    for cand in (f"{d_name}Port", f"{d_name}Interface", f"{d_name}Port2"):
        if cand not in taken:
            return cand
    raise RuntimeError("no free port name")


def _annotation_ids(cls: ast.ClassDef) -> set[int]:
    ids = set()
    for n in ast.walk(cls):
        anns = []
        if isinstance(n, ast.arg) and n.annotation is not None:
            anns.append(n.annotation)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.returns is not None:
            anns.append(n.returns)
        if isinstance(n, ast.AnnAssign):
            anns.append(n.annotation)
        for a in anns:
            ids |= {id(c) for c in ast.walk(a)}
    return ids


def _members(cls: ast.ClassDef, holders: set[str], self_attrs: set[str], d_cls: ast.ClassDef | None, v2: bool = False) -> list[str]:
    """Protocol members C actually uses on D-typed names: methods as
    Callable attributes, data as Any."""
    used = set()
    for n in ast.walk(cls):
        if isinstance(n, ast.Attribute):
            v = n.value
            if isinstance(v, ast.Name) and v.id in holders:
                used.add(n.attr)
            elif (isinstance(v, ast.Attribute) and isinstance(v.value, ast.Name)
                  and v.value.id == "self" and v.attr in self_attrs):
                used.add(n.attr)
    methods = {n.name for n in (d_cls.body if d_cls else []) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    INVERT_STATS.append((len(used), len({m for m in methods if not m.startswith("_")})))  # (members used by C, D's public methods)
    if v2:
        return _members_v2(used, d_cls)
    if not used:  # annotation-only use: the port mirrors D's public surface instead of being empty
        used = {m for m in methods if not m.startswith("_")}
    return [f"    {m}: Callable[..., Any]" if m in methods else f"    {m}: Any" for m in sorted(used)]


def _members_v2(used: set[str], d_cls: ast.ClassDef | None) -> list[str]:
    """v2: D's public surface plus whatever C uses, each a read-only property
    (a method satisfies ``Callable``, an attribute or property satisfies ``Any``)."""
    meths, data = set(), set()
    for n in (d_cls.body if d_cls else []):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            is_prop = any(isinstance(x, ast.Name) and x.id in ("property", "cached_property") for x in n.decorator_list)
            (data if is_prop else meths).add(n.name)
            if n.name == "__init__":
                data |= {t.attr for a in ast.walk(n) if isinstance(a, (ast.Assign, ast.AnnAssign))
                         for t in (a.targets if isinstance(a, ast.Assign) else [a.target])
                         if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"}
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            data.add(n.target.id)
    names = used | {m for m in meths | data if not m.startswith("_")}
    return [f"    @property\n    def {m}(self) -> {'Callable[..., Any]' if m in meths and m not in data else 'Any'}: ..."
            for m in sorted(names)]


def _retype_overrides(sources: dict[str, str], s_mod: str, c_name: str, c_methods: set[str],
                      t_mod: str, d_name: str, port: str) -> None:
    """v2: subclasses of C take the port in the signatures of the methods they
    override, so the renamed base stays a valid supertype. Importing the port
    from S adds no edge: a subclass already imports C from S."""
    for mp in sorted(sources):
        m = modname(mp)
        k = _Text(sources[mp])
        kb = _bindings(k.tree)
        hits = []
        for K in (n for n in ast.walk(k.tree) if isinstance(n, ast.ClassDef)):
            if not any((m == s_mod and isinstance(b, ast.Name) and b.id == c_name) or _refs_to(b, s_mod, c_name, kb) for b in K.bases):
                continue
            for f in K.body:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name in c_methods:
                    anns = [a.annotation for a in ast.walk(f.args) if isinstance(a, ast.arg) and a.annotation] + ([f.returns] if f.returns else [])
                    for a in anns:
                        hits += _refs_to(a, t_mod, d_name, kb)
                        if m == t_mod:
                            hits += [x for x in ast.walk(a) if isinstance(x, ast.Name) and x.id == d_name]
        if not hits:
            continue
        for h in {id(h): h for h in hits}.values():
            k.replace(h, port)
        k.apply()
        if m != s_mod:
            _ensure_import(k, s_mod, [port])
            k.apply()
        sources[mp] = k.text


def _invert_one(sources: dict[str, str], pattern: str, roots: set[str],
                c: Def, d: Def, log: list[str], ports: dict[tuple[str, str], str], v2: bool = False) -> str | None:
    """Apply one INVERT; return a failure reason or None. ``ports`` maps
    (source module, target class) to the Port class already created there."""
    (s_mod, c_name), (t_mod, d_name) = c, d
    sp, tp = _path(s_mod), _path(t_mod)
    t = _Text(sources[sp])
    bind = _bindings(t.tree)
    cls = next((n for n in t.tree.body if isinstance(n, ast.ClassDef) and n.name == c_name), None)
    if cls is None:
        return "class not found"
    hits = _refs_to(cls, t_mod, d_name, bind)
    if not hits:
        return "no reference found"
    if any(h in cls.bases or (isinstance(h, ast.Attribute) and h in cls.bases) for h in hits):
        return "inheritance"
    ann_ids = _annotation_ids(cls)
    init = next((n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
    injections: list[tuple[ast.AST, str, str, str]] = []  # (node, var, ctor text, kind: self|local|expr)
    parent = {c: n for n in ast.walk(init) for c in ast.iter_child_nodes(n)} if init else {}
    taken = {a.arg for a in ast.walk(init) if isinstance(a, ast.arg)} if init else set()
    for h in hits:
        if id(h) in ann_ids:
            continue
        call = parent.get(h)
        if not (isinstance(call, ast.Call) and call.func is h):
            return "construction outside __init__ assignment or non-annotation use"
        if call.keywords or not all(isinstance(a, CONST) for a in call.args):
            return "constructor arguments are not constants"
        stmt = parent.get(call)
        ctor = t.text[slice(*t.span(call))]
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
            injections.append((stmt, stmt.targets[0].id, ctor, "local"))
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Attribute) \
                and isinstance(stmt.targets[0].value, ast.Name) and stmt.targets[0].value.id == "self":
            injections.append((stmt, stmt.targets[0].attr, ctor, "self"))
        else:
            # nested construction (``x = Service(D())``, ``store or D()``, a default block):
            # the D(...) expression itself becomes the injected parameter
            var = _snake(d_name)
            while var in taken:
                var += "_"
            taken.add(var)
            injections.append((call, var, ctor, "expr"))
    if len(injections) > 1:
        return "several instances constructed"

    # construction sites of C across the program, and whether they may import T
    forb = set(rules_for(pattern).forbidden_edges)
    g = check(sources, pattern, 1).graph
    sites: list[tuple[str, ast.Call]] = []
    for mp, code in sources.items():
        m = modname(mp)
        mtree = ast.parse(code)
        mbind = _bindings(mtree)
        for n in ast.walk(mtree):
            if isinstance(n, ast.Call) and (
                (m == s_mod and isinstance(n.func, ast.Name) and n.func.id == c_name)
                or (m != s_mod and n.func in _refs_to(n, s_mod, c_name, mbind))):
                sites.append((mp, n))
    # a site that may not import T (same module, or a forbidden layer) is
    # relocated: it calls a builder in the composition root of S's role instead
    reloc: set[str] = set()
    if injections:
        for mp, call in sites:
            m = modname(mp)
            if m == s_mod or (not _is_root(rules_for(pattern), m) and (g.module_role(m), g.module_role(t_mod)) in forb):
                reloc.add(mp)
    role = g.module_role(s_mod)
    root_mod = next((modname(q) for q in sorted(sources) if _is_root(rules_for(pattern), modname(q)) and g.module_role(modname(q)) == role), f"{role}_main")
    if reloc and _is_root(rules_for(pattern), s_mod):
        return "construction site is itself a root"

    # --- edit S -----------------------------------------------------------
    port = ports.get((s_mod, d_name))
    d_tree = ast.parse(sources[tp]) if tp in sources else None
    d_cls = next((n for n in (d_tree.body if d_tree else []) if isinstance(n, ast.ClassDef) and n.name == d_name), None)
    holders = {a.arg for n in ast.walk(cls) if isinstance(n, ast.arg) for a in [n]
               if a.annotation is not None and _refs_to(a.annotation, t_mod, d_name, bind)}
    self_attrs = {var for _, var, _, kind in injections if kind == "self"} | {
        n.target.attr for n in ast.walk(cls) if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Attribute)
        and _refs_to(n.annotation, t_mod, d_name, bind)}
    holders |= {var for _, var, _, kind in injections if kind != "self"}
    new_port = port is None
    if new_port:
        port = _port_name(t.tree, d_name)
    members = _members(cls, holders, self_attrs, d_cls, v2)
    c_methods = {f.name for f in cls.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
    renamed = any(id(h) in ann_ids for h in hits)
    for h in hits:
        if id(h) in ann_ids:
            t.replace(h, port)
    for node, var, _, kind in injections:
        if kind == "self":
            t.replace(node, f"self.{var} = {var}")
        elif kind == "local":
            t.edits.append((*t.line_span(node), ""))
        else:
            t.replace(node, var)
        args = init.args
        args.kwonlyargs.append(ast.arg(arg=var, annotation=ast.Name(id=port)))
        args.kw_defaults.append(None)
        header_end = t.off(init.body[0].lineno, 0)
        header_start = t.off(init.lineno, init.col_offset)
        ret = f" -> {ast.unparse(init.returns)}" if init.returns else ""
        # the header is rewritten whole: annotation edits inside it would overlap
        t.edits = [e for e in t.edits if not (header_start <= e[0] < header_end)]
        header = f"def __init__({ast.unparse(args)}){ret}:\n"
        header = re.sub(rf"\b(?:{re.escape(t_mod)}\.)?{d_name}\b", port, header)
        t.edits.append((header_start, header_end, header))
    if new_port:
        body = "\n".join(members) if members else f'    """Interface extracted from {t_mod}.{d_name}."""'
        _insert_after_imports(t, f"\n\nclass {port}(Protocol):\n{body}\n")
        ports[(s_mod, d_name)] = port
    t.apply()
    # typing imports, and drop the T import if nothing in S still uses D
    need = ["Protocol"] + (["Any"] if any("Any" in m for m in members) else []) \
        + (["Callable"] if any("Callable" in m for m in members) else [])
    _ensure_import(t, "typing", need)
    t.apply()
    bind = _bindings(t.tree)
    if not _refs_to(t.tree, t_mod, d_name, bind):
        for n in t.tree.body:
            if isinstance(n, ast.ImportFrom) and n.module == t_mod and any(a.name == d_name for a in n.names):
                if len(n.names) == 1:
                    t.edits.append((*t.line_span(n), ""))
                else:
                    n.names = [a for a in n.names if a.name != d_name]
                    t.replace(n, ast.unparse(n))
            elif isinstance(n, ast.Import) and any(a.name == t_mod for a in n.names):
                alias = next(a.asname or a.name for a in n.names if a.name == t_mod)
                still = any(isinstance(c, ast.Attribute) and isinstance(c.value, ast.Name) and c.value.id == alias
                            for c in ast.walk(t.tree))
                if not still:
                    t.edits.append((*t.line_span(n), ""))
        t.apply()
    sources[sp] = t.text
    if v2 and renamed:
        _retype_overrides(sources, s_mod, c_name, c_methods, t_mod, d_name, port)

    # --- wire construction sites --------------------------------------------
    for _, var, ctor, _ in injections:
        # S may have written ``t.D(...)``; the site imports D by name (seen 2026-10-29: NameError at the root)
        ctor = re.sub(rf"^{re.escape(t_mod)}\.{d_name}\b", d_name, ctor)
        builder = f"build_{_snake(c_name)}"
        for mp in sorted({mp for mp, _ in sites}):
            mt = _Text(sources[mp])
            mbind = _bindings(mt.tree)
            calls = [n for n in ast.walk(mt.tree) if isinstance(n, ast.Call) and (
                (modname(mp) == s_mod and isinstance(n.func, ast.Name) and n.func.id == c_name)
                or n.func in _refs_to(n, s_mod, c_name, mbind))]
            if mp in reloc:
                for call in calls:
                    mt.replace(call.func, builder)
                mt.apply()
                _ensure_import(mt, root_mod, [builder])
                mt.apply()
                one = {mp: mt.text}
                _break_root_import_cycles(one, {root_mod}, log)
                if modname(mp) == s_mod and any(isinstance(n, ast.ImportFrom) and n.module == root_mod for n in ast.parse(one[mp]).body):
                    return "construction site at module scope cannot import its root without a cycle"
                sources[mp] = one[mp]
                _add_builder(sources, root_mod, s_mod, c_name, builder, t_mod, d_name, var, ctor)
                continue
            for call in calls:
                end = mt.span(call)[1] - 1  # the ')'
                # a multi-line call may end ",\n)" : insert before that trailing comma
                head = mt.text[:end].rstrip()
                if (call.args or call.keywords) and head.endswith(","):
                    at = len(head)  # right after that comma
                    mt.edits.append((at, at, f" {var}={ctor},"))
                    continue
                sep = "" if not (call.args or call.keywords) else ", "
                mt.edits.append((end, end, f"{sep}{var}={ctor}"))
            mt.apply()
            _ensure_import(mt, t_mod, [d_name])
            mt.apply()
            sources[mp] = mt.text
    log.append(f"INVERT {s_mod}:{c_name} -/-> {t_mod}:{d_name} via {port}"
               + (f" (injected {injections[0][1]} at {len(sites)} site(s), {len(reloc)} relocated to {root_mod})" if injections else ""))
    return None


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------


def _role_edges(graph, roots: set[str]) -> set[tuple[str, str]]:
    # edges leaving a root (wiring) and edges into a root (a relocated
    # construction site calling its builder) are consequences of the plan,
    # not part of the planner's graph; the checker still judges them
    return {(graph.module_role(a), graph.module_role(b)) for (a, b) in graph.edges
            if a not in roots and b not in roots and graph.module_role(a) and graph.module_role(b)}


def execute(sources: dict[str, str], p: Plan, pattern: str, level: int, v2: bool = False) -> ExecResult:
    log: list[str] = []
    before = dict(sources)
    out = dict(sources)
    rules = rules_for(pattern)
    roots = {modname(q) for q in out if _is_root(rules, modname(q))} | {m for m in p.new_modules if _is_root(rules, m)}
    res = ExecResult(sources=out)
    if p.status != "sat":
        res.failed.append(("plan", p.status))
        return res
    if p.moves:
        try:
            out = _rope_moves(out, p.moves, log)
            res.applied += [f"MOVE {d[0]}:{d[1]}->{dst}" for d, _, dst in p.moves]
        except Exception as exc:  # rope raised: keep the originals, report
            res.failed.append(("MOVE", f"{type(exc).__name__}: {exc}"))
            res.log = "\n".join(log)
            return res
        _break_root_import_cycles(out, roots, log)
    ports: dict[tuple[str, str], str] = {}
    for c, d in p.inverts:
        trial, trial_ports = dict(out), dict(ports)
        try:
            reason = _invert_one(trial, pattern, roots, c, d, log, trial_ports, v2)
        except Exception as exc:  # template bug: fail this op, keep going
            reason = f"{type(exc).__name__}: {exc}"
        if reason:
            res.failed.append((f"INVERT {c[0]}:{c[1]}->{d[0]}:{d[1]}", reason))
        else:
            out, ports = trial, trial_ports
            res.applied.append(f"INVERT {c[0]}:{c[1]}->{d[0]}:{d[1]}")
    res.sources = out
    roots |= {modname(q) for q in out if _is_root(rules, modname(q))}  # a root created by relocation
    st: Status = check(out, pattern, level)
    res.valid = st.z3_valid and st.labeller_valid
    if st.parsed:
        defs, refs = def_graph(before)
        g0 = check(before, pattern, level).graph
        pred = predicted_graph(p, pattern, refs, class_props(before), g0.cbo)
        res.fidelity = res.valid and _role_edges(pred, roots) == _role_edges(st.graph, roots)
        res.preservation = preservation(inventory(before, pattern), inventory(out, pattern))
    res.log = "\n".join(log)
    return res
