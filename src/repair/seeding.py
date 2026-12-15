"""Definition-level architectural mutation operators (RQ4 seeded benchmark).

The 58 natural violations are too easy to separate planners: 53 are one
move, none exceeds the coupling cap, one interacts. These operators take a
CLEAN benchmark program and inject violations whose repair is known by
construction: the inverse edit bounds the cost from above.

Each operator returns an ``Injected`` (new sources + record) or a string
naming why it could not apply to that program. Deterministic given ``rng``.

Import form: injected cross-module references use ``import t`` / ``t.D``
(not ``from t import D``) and never target a module that already imports
the source, so the mutant still imports under every entry order. The one
exception is ``inject_cbo``, which must use ``from m import Cls`` because
the extractor's CBO counts only unqualified class names; its peers live in
fresh helper modules that import nothing.
"""

from __future__ import annotations

import ast
import random
from dataclasses import dataclass, field

from repair.defgraph import class_props, def_graph, modname
from repair.executor import _Text, _insert_after_imports
from repair.loop import THRESHOLD, _is_root, check, rules_for
from rules.spec import ROLES_BY_PATTERN


@dataclass
class Injected:
    sources: dict[str, str]
    operator: str
    params: dict
    expected: dict  # feasible, cost_upper_bound, min_inverts
    level: int  # level the mutant must be checked at
    notes: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# program facts
# ---------------------------------------------------------------------------


class _Prog:
    def __init__(self, sources: dict[str, str], pattern: str, level: int) -> None:
        self.sources, self.pattern, self.level = dict(sources), pattern, level
        self.rules = rules_for(pattern)
        self.forb = set(self.rules.forbidden_edges)
        self.graph = check(sources, pattern, level).graph
        self.trees = {modname(p): ast.parse(c) for p, c in sources.items()}
        self.path = {modname(p): p for p in sources}
        self.defs, self.refs = def_graph(sources)
        self.props = class_props(sources)

    def role(self, m):
        return self.graph.module_role(m)

    def is_root(self, m):
        return _is_root(self.rules, m)

    def classes(self, m):
        return [n for n in self.trees[m].body if isinstance(n, ast.ClassDef)]

    def functions(self, m):
        return [n for n in self.trees[m].body if isinstance(n, ast.FunctionDef)]

    def imports(self, m) -> set[str]:
        out = set()
        for n in ast.walk(self.trees[m]):
            if isinstance(n, ast.Import):
                out |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module:
                out.add(n.module)
        return out

    def modules_of_role(self, role, root_ok=False):
        return sorted(m for m in self.trees if self.role(m) == role and (root_ok or not self.is_root(m)))

    def reaches(self, a, b) -> bool:
        """Does module a import b, directly or transitively?"""
        seen, todo = set(), [a]
        while todo:
            m = todo.pop()
            for n in self.imports(m):
                if n == b:
                    return True
                if n in self.trees and n not in seen:
                    seen.add(n)
                    todo.append(n)
        return False

    def targets(self, s_mod, t_role, want, cycles_ok=False):
        """Modules of role t_role that do not (transitively) import s_mod and
        hold a class/function: a new s->t import must not close a cycle."""
        out = []
        for t in self.modules_of_role(t_role, root_ok=True):
            if t == s_mod or (not cycles_ok and self.reaches(t, s_mod)):
                continue
            items = self.classes(t) if want == "class" else self.functions(t)
            if items:
                out.append((t, items))
        return out


def _no_required_args(cls: ast.ClassDef) -> bool:
    init = next((n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
    if init is None:
        return not cls.bases  # inherited __init__ unknown: be conservative
    a = init.args
    required = len(a.args) - 1 - len(a.defaults) + sum(1 for d in a.kw_defaults if d is None)
    return required <= 0 and a.vararg is None


def _append_method(text: str, cls: ast.ClassDef, lines: list[str]) -> str:
    t = _Text(text)
    indent = " " * cls.body[0].col_offset
    at = t.line_span(cls)[1]
    block = "\n" + "\n".join(indent + ln if ln else "" for ln in lines) + "\n"
    t.edits.append((at, at, block))
    return t.apply()


def _append_to_init(text: str, cls: ast.ClassDef, stmt: str) -> str:
    init = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
    t = _Text(text)
    indent = " " * init.body[0].col_offset
    at = t.line_span(init)[1]
    t.edits.append((at, at, f"{indent}{stmt}\n"))
    return t.apply()


def _add_import(text: str, line: str) -> str:
    t = _Text(text)
    _insert_after_imports(t, line)
    return t.apply()


def _append_tail(text: str, block: str) -> str:
    return text.rstrip("\n") + "\n\n\n" + block.rstrip("\n") + "\n"


# ---------------------------------------------------------------------------
# operators
# ---------------------------------------------------------------------------


def inject_forbidden_ref(sample, rng: random.Random, role_pair=None) -> Injected | str:
    """One class->class reference across a forbidden layer pair, as an
    annotation or an ``__init__`` construction (the two INVERT shapes)."""
    P = _Prog(sample.sources, sample.pattern, sample.level)
    pairs = [role_pair] if role_pair else sorted(P.forb)
    rng.shuffle(pairs)
    for s_role, t_role in pairs:
        for s_mod in rng.sample(P.modules_of_role(s_role), len(P.modules_of_role(s_role))):
            cands = [c for c in P.classes(s_mod)]
            if not cands:
                continue
            tgts = P.targets(s_mod, t_role, "class")
            if not tgts:
                continue
            t_mod, t_classes = rng.choice(tgts)
            D = rng.choice(t_classes)
            C = rng.choice(cands)
            has_init = any(isinstance(n, ast.FunctionDef) and n.name == "__init__" for n in C.body)
            shape = rng.choice(["annotation", "init"]) if has_init and _no_required_args(D) else "annotation"
            text = P.sources[P.path[s_mod]]
            if shape == "annotation":
                text = _append_method(text, C, [f"def _seed_use_{D.name.lower()}(self, dep: {t_mod}.{D.name}):", f"    return dep"])
            else:
                text = _append_to_init(text, C, f"self._seed_{D.name.lower()} = {t_mod}.{D.name}()")
                C2 = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == C.name)
                text = _append_method(text, C2, [f"def _seed_get_{D.name.lower()}(self):", f"    return self._seed_{D.name.lower()}"])
            text = _add_import(text, f"import {t_mod}")
            out = dict(P.sources)
            out[P.path[s_mod]] = text
            return Injected(out, "forbidden_ref",
                            {"source": f"{s_mod}:{C.name}", "target": f"{t_mod}:{D.name}", "pair": [s_role, t_role], "shape": shape},
                            {"feasible": True, "cost_upper_bound": 5, "min_inverts": 1}, sample.level)
    return "no (source class, target class) pair without a back-import"


def inject_interacting(sample, rng: random.Random, k: int = 2) -> Injected | str:
    """k wiring FUNCTIONS in a property-carrying module, each referencing a
    class in the L2 target layer and a class in an L1-forbidden layer. The
    global optimum moves the k functions to a composition root (clears L1
    and L2 at once); a one-rule-at-a-time repair that meets the L2 rule
    first may instead move the property carrier (cost 3) and then still
    have to move the functions."""
    if sample.level < 2:
        return "level 1 program: no conditional rule to interact with"
    P = _Prog(sample.sources, sample.pattern, sample.level)
    rules = list(P.rules.conditional_rules)
    rng.shuffle(rules)
    for r in rules:
        carriers = [m for (m, c), ps in P.props.items() if r.property_name in ps and P.role(m) == r.source_role and not P.is_root(m)]
        for s_mod in carriers:
            t1_roles = sorted(t for (s, t) in P.forb if s == r.source_role and t != r.target_role)
            # imports go INSIDE the seeded functions: resolved at call time, so a
            # target that imports this module back is fine (no load-time cycle)
            t2 = P.targets(s_mod, r.target_role, "class", cycles_ok=True)
            t1 = [x for tr in t1_roles for x in P.targets(s_mod, tr, "class", cycles_ok=True)]
            if not t2 or not t1:
                continue
            t1_mod, t1_cls = rng.choice(t1)
            t2_mod, t2_cls = rng.choice(t2)
            text = P.sources[P.path[s_mod]]
            names = []
            for i in range(k):
                d1, d2 = rng.choice(t1_cls), rng.choice(t2_cls)
                names.append(f"_seed_wire_{i}")
                text = _append_tail(text, f"def _seed_wire_{i}():\n    import {t1_mod}\n    import {t2_mod}\n"
                                          f"    return ({t1_mod}.{d1.name}, {t2_mod}.{d2.name})")
            out = dict(P.sources)
            out[P.path[s_mod]] = text
            has_root = any(P.is_root(m) and P.role(m) == r.source_role for m in P.trees)
            return Injected(out, "interacting",
                            {"module": s_mod, "rule": r.rule_id, "k": k, "functions": names, "l1_target": t1_mod, "l2_target": t2_mod},
                            {"feasible": True, "cost_upper_bound": 2 * k + (0 if has_root else 1), "min_inverts": 0}, sample.level)
    return "no property-carrying module with both an L1 and an L2 target available"


def inject_fanout(sample, rng: random.Random) -> Injected | str:
    """Second interacting shape: ONE class gains references into TWO
    different forbidden layers (CA domain -> two of application /
    presentation / infrastructure; MVC model -> controller and view), one as
    an annotation and one as an ``__init__`` construction when possible. No
    single move can clear both (the class may not leave its layer); the
    optimum is two inversions. Hexagonal has no role with two forbidden
    targets, so the operator does not apply there."""
    P = _Prog(sample.sources, sample.pattern, sample.level)
    by_src = {}
    for s_role, t_role in sorted(P.forb):
        by_src.setdefault(s_role, []).append(t_role)
    srcs = [r for r, ts in by_src.items() if len(ts) >= 2]
    rng.shuffle(srcs)
    for s_role in srcs:
        for s_mod in rng.sample(P.modules_of_role(s_role), len(P.modules_of_role(s_role))):
            cands = P.classes(s_mod)
            if not cands:
                continue
            avail = [(t_role, tg) for t_role in by_src[s_role] for tg in P.targets(s_mod, t_role, "class")]
            roles_avail = sorted({t for t, _ in avail})
            if len(roles_avail) < 2:
                continue
            r1, r2 = rng.sample(roles_avail, 2)
            (t1_mod, t1_cls) = rng.choice([tg for t, tg in avail if t == r1])
            (t2_mod, t2_cls) = rng.choice([tg for t, tg in avail if t == r2])
            if t1_mod == t2_mod:
                continue
            C = rng.choice(cands)
            D1, D2 = rng.choice(t1_cls), rng.choice(t2_cls)
            has_init = any(isinstance(n, ast.FunctionDef) and n.name == "__init__" for n in C.body)
            text = P.sources[P.path[s_mod]]
            text = _append_method(text, C, [f"def _seed_use_{D1.name.lower()}(self, dep: {t1_mod}.{D1.name}):", "    return dep"])
            C2 = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == C.name)
            if has_init and _no_required_args(D2):
                text = _append_to_init(text, C2, f"self._seed_{D2.name.lower()} = {t2_mod}.{D2.name}()")
                C3 = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == C.name)
                text = _append_method(text, C3, [f"def _seed_get_{D2.name.lower()}(self):", f"    return self._seed_{D2.name.lower()}"])
                shape2 = "init"
            else:
                text = _append_method(text, C2, [f"def _seed_use_{D2.name.lower()}(self, dep: {t2_mod}.{D2.name}):", "    return dep"])
                shape2 = "annotation"
            text = _add_import(text, f"import {t1_mod}")
            text = _add_import(text, f"import {t2_mod}")
            out = dict(P.sources)
            out[P.path[s_mod]] = text
            return Injected(out, "interacting",
                            {"shape": "fanout", "source": f"{s_mod}:{C.name}", "targets": [f"{t1_mod}:{D1.name}", f"{t2_mod}:{D2.name}"],
                             "pairs": [[s_role, r1], [s_role, r2]], "shapes": ["annotation", shape2], "k": 2},
                            {"feasible": True, "cost_upper_bound": 10, "min_inverts": 2}, sample.level)
    return "no class with two reachable forbidden target layers"


def inject_cbo_local(sample, rng: random.Random) -> Injected | str:
    """Second infeasible shape: push a class above the coupling cap with
    SAME-MODULE peers only. Those references are not invertible and the
    class may not leave its layer, so no v1 operation lowers its CBO:
    the planner must certify UNSAT with core rule_L3_CBO9_<class>."""
    P = _Prog(sample.sources, sample.pattern, 3)
    mods = [m for m in P.trees if not P.is_root(m) and P.classes(m) and P.role(m)]
    rng.shuffle(mods)
    for s_mod in mods:
        C = rng.choice(P.classes(s_mod))
        cbo_now = P.graph.cbo.get(C.name, 0)
        invertible = sum(1 for d in P.refs.get((s_mod, C.name), ()) if P.defs.get(d) == "class" and d[0] != s_mod)
        n_local = THRESHOLD + 1 - cbo_now + invertible  # excess must exceed what inversion can remove
        names = [f"SeedLocal{i}" for i in range(n_local)]
        text = P.sources[P.path[s_mod]]
        # constructed in the body (resolved at call time): the peers are appended
        # after this class, so an annotation would NameError at import
        text = _append_method(text, C, ["def _seed_local(self):", f"    return ({', '.join(f'{n}()' for n in names)},)"])
        peer = 'class {n}:\n    """Seeded same-module peer."""\n\n    def ping(self):\n        return {i}\n'
        text = _append_tail(text, "\n\n".join(peer.format(n=n, i=i) for i, n in enumerate(names)))
        out = dict(P.sources)
        out[P.path[s_mod]] = text
        return Injected(out, "infeasible",
                        {"form": "cbo_local", "class": f"{s_mod}:{C.name}", "cbo_before": cbo_now, "n_local": n_local, "invertible": invertible},
                        {"feasible": False, "cost_upper_bound": None, "min_inverts": None}, 3)
    return "no non-root module with a class"


def inject_cbo(sample, rng: random.Random, n_extra: int = 3) -> Injected | str:
    """Raise one class above the coupling cap with ``from m import Cls``
    references (parameter annotations) to peers in fresh helper modules,
    half in a legal layer and half in a forbidden one when the source role
    has one. Checked at level 3. Every injected reference is cross-module class->class, so the
    planner can invert it; min_inverts = cbo_after - N."""
    P = _Prog(sample.sources, sample.pattern, 3)
    mods = [m for m in P.trees if not P.is_root(m) and P.classes(m)]
    rng.shuffle(mods)
    for s_mod in mods:
        s_role = P.role(s_mod)
        if s_role is None:
            continue
        C = rng.choice(P.classes(s_mod))
        cbo_now = P.graph.cbo.get(C.name, 0)
        need_total = max(n_extra, THRESHOLD + 1 - cbo_now)
        # a conditional rule whose property this module carries forbids its target role too
        carried = set().union(*(ps for (m, _), ps in P.props.items() if m == s_mod), set())
        illegal = P.forb | {(s_role, r.target_role) for r in P.rules.conditional_rules
                            if r.source_role == s_role and r.property_name in carried}
        legal = [r for r in ROLES_BY_PATTERN[sample.pattern] if (s_role, r) not in illegal]
        forb = [r for r in ROLES_BY_PATTERN[sample.pattern] if (s_role, r) in illegal]
        if not legal:
            continue
        plan_roles = []
        for i in range(need_total):
            plan_roles.append(rng.choice(forb) if forb and i % 2 == 1 else rng.choice(legal))
        out = dict(P.sources)
        imports, exprs, n_forb = [], [], 0
        for role in sorted(set(plan_roles)):
            helper = f"{role}_seedpeers"
            body = []
            for i in range(plan_roles.count(role)):
                body.append(f'class SeedPeer{role.capitalize()}{i}:\n    """Seeded coupling peer."""\n\n    def ping(self):\n        return {i}\n')
            out[f"{helper}.py"] = '"""Seeded coupling peers (helper module, imports nothing)."""\n\n\n' + "\n\n".join(body)
            names = [f"SeedPeer{role.capitalize()}{i}" for i in range(plan_roles.count(role))]
            imports.append(f"from {helper} import {', '.join(names)}")
            exprs += [f"{n}()" for n in names]
            if (s_role, role) in illegal:
                n_forb += len(names)
        text = P.sources[P.path[s_mod]]
        # annotation shape: the INVERT template supports it, so the executor is exercised
        params = ", ".join(f"p{i}: {e[:-2]}" for i, e in enumerate(exprs))
        text = _append_method(text, C, [f"def _seed_couplings(self, {params}):", f"    return ({', '.join(f'p{i}' for i in range(len(exprs)))},)"])
        for line in imports:
            text = _add_import(text, line)
        out[P.path[s_mod]] = text
        cbo_after = cbo_now + need_total
        need = cbo_after - THRESHOLD
        invertible = need_total + sum(1 for d in P.refs.get((s_mod, C.name), ()) if P.defs.get(d) == "class" and d[0] != s_mod)
        return Injected(out, "cbo",
                        {"class": f"{s_mod}:{C.name}", "cbo_before": cbo_now, "cbo_after": cbo_after, "n_forbidden_refs": n_forb,
                         "helpers": sorted(m for m in out if m.endswith("_seedpeers.py"))},
                        {"feasible": invertible >= need, "cost_upper_bound": 5 * max(need, n_forb), "min_inverts": max(need, n_forb)}, 3)
    return "no non-root module with a class"


def inject_infeasible(sample, rng: random.Random) -> Injected | str:
    """A forbidden reference no v1 operation can repair: a class calling a
    FUNCTION across the boundary (not invertible, class cannot leave its
    layer), or failing that a module-scope reference (pinned)."""
    P = _Prog(sample.sources, sample.pattern, sample.level)
    pairs = sorted(P.forb)
    rng.shuffle(pairs)
    for s_role, t_role in pairs:
        for s_mod in P.modules_of_role(s_role):
            cands = P.classes(s_mod)
            fn_tgts = P.targets(s_mod, t_role, "function")
            cls_tgts = P.targets(s_mod, t_role, "class")
            text = P.sources[P.path[s_mod]]
            if cands and fn_tgts:
                t_mod, fns = rng.choice(fn_tgts)
                f, C = rng.choice(fns), rng.choice(cands)
                text = _append_method(text, C, [f"def _seed_call_{f.name}(self):", f"    return {t_mod}.{f.name}"])
                form = "class_to_function"
                detail = f"{s_mod}:{C.name} -> {t_mod}:{f.name}"
            elif cls_tgts:
                t_mod, classes = rng.choice(cls_tgts)
                D = rng.choice(classes)
                text = _append_tail(text, f"_SEED_REF = {t_mod}.{D.name}")
                form = "module_scope"
                detail = f"{s_mod}:<module> -> {t_mod}:{D.name}"
            else:
                continue
            text = _add_import(text, f"import {t_mod}")
            out = dict(P.sources)
            out[P.path[s_mod]] = text
            return Injected(out, "infeasible", {"form": form, "ref": detail, "pair": [s_role, t_role]},
                            {"feasible": False, "cost_upper_bound": None, "min_inverts": None}, sample.level)
    return "no forbidden pair with a target module"


OPERATORS = {
    "forbidden_ref": inject_forbidden_ref,
    "interacting": inject_interacting,
    "cbo": inject_cbo,
    "infeasible": inject_infeasible,
}
# v2 adds a second shape per class; build_seeded alternates between them
SHAPES = {
    "interacting": [inject_interacting, inject_fanout],
    "infeasible": [inject_infeasible, inject_cbo_local],
}
