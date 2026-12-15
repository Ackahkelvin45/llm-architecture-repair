"""SMT-based architectural repair planner (RQ4).

Given a program's definition-level graph and the exception-aware rule set,
Z3 Optimize returns the minimum-cost LEGITIMATE repair plan, or UNSAT with
a minimal core naming the rules no plan can satisfy.

Operations (v1):
  MOVE    a definition to another module of the SAME role (existing, or one
          fresh module per role); a FUNCTION may also move to a composition
          root of its role (fresh ``{role}_main`` if none). Classes never
          enter a root they do not already occupy. Cross-role moves are
          illegal: they satisfy a filename-role checker without repairing
          anything (role laundering).
  INVERT  a class->class reference: an interface in the source layer lifts
          the forbidden edge for that one reference.
  DROP    unused imports: implicit, since def_graph records only used refs.
  RE-ROLE scoped out of v1: on the benchmark it is pure laundering (57/58).

CBO (dependency-inversion reading, interfaces not counted): MOVE never
changes class-level CBO; INVERT replaces a concrete reference with a
Protocol, which is not counted, so a class with cbo > N must invert at
least cbo - N of its cross-module class->class references (fewer
invertible references than that is UNSAT, correctly).

All soft constraints share ONE id so Z3 minimises a single weighted sum;
distinct ids silently switch to lexicographic optimisation.
"""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field

import z3

from extractor.ast_extractor import DependencyGraph, ModuleNode
from labeller.ground_truth import GroundTruthLabeller
from repair.defgraph import Def, class_props, def_graph
from repair.loop import THRESHOLD, _is_root, check, rules_for
from rules.spec import ROLES_BY_PATTERN
from symbolic.z3_guardrail import SymbolicGuardrail


@dataclass(frozen=True)
class Costs:
    move: int = 2
    fresh_module: int = 1  # on top of move: MOVE to a fresh module costs 3
    invert: int = 5


@dataclass
class Plan:
    status: str  # sat | unsat | unknown
    cost: int | None = None
    moves: list[tuple[Def, str, str]] = field(default_factory=list)  # (def, from, to)
    inverts: list[tuple[Def, Def]] = field(default_factory=list)
    new_modules: list[str] = field(default_factory=list)
    unsat_core: list[str] = field(default_factory=list)
    solve_seconds: float = 0.0
    n_bool: int = 0
    n_clauses: int = 0
    # inputs kept for verify()/predicted_graph(); not part of the result proper
    _where: dict[Def, str] = field(default_factory=dict, repr=False)
    _mods: dict[str, str] = field(default_factory=dict, repr=False)


class _Encoding:
    """Hard/soft constraint lists shared by the Optimize and the core path."""

    def __init__(self, pattern, level, modules, roots, defs, refs, props, cbo, costs, threshold):
        # a private context: Z3's shared one keeps state between solves, which
        # changed the choice among equal-cost plans within a long process
        self.ctx = z3.Context()
        rules = rules_for(pattern)
        self.rules = rules
        forb = set(rules.forbidden_edges)
        mods = dict(modules)
        root = set(roots)
        for R in ROLES_BY_PATTERN[pattern]:
            mods[f"{R}_fresh"] = R
            if not any(mods[m] == R and m in root for m in modules):
                mods[f"{R}_main"] = R
                root.add(f"{R}_main")
        self.mods, self.root = mods, root
        self.new_mods = sorted(m for m in mods if m not in modules)
        D = sorted(defs)
        self.loc = {d: {m: z3.Bool(f"loc|{d[0]}:{d[1]}|{m}", self.ctx) for m in sorted(mods)} for d in D}
        self.new = {m: z3.Bool(f"new|{m}", self.ctx) for m in self.new_mods}
        self.inv: dict[tuple[Def, Def], z3.BoolRef] = {}
        self.hard: list[tuple[str, z3.BoolRef]] = []  # (group, constraint)
        self.soft: list[tuple[z3.BoolRef, int]] = []
        by_role = defaultdict(list)
        for m in sorted(mods):
            by_role[mods[m]].append(m)

        for d in D:
            self.hard.append(("legality", z3.PbEq([(v, 1) for v in self.loc[d].values()], 1)))
            home, kind = d[0], defs[d]
            for m in sorted(mods):
                if m == home:
                    continue
                # same role always; a root destination only for functions
                legal = kind != "module-scope" and mods[m] == modules[home] and (m not in root or kind == "function")
                if not legal:
                    self.hard.append(("legality", z3.Not(self.loc[d][m])))
            self.soft.append((self.loc[d][home], costs.move))
        for m in self.new_mods:
            for d in D:
                self.hard.append(("legality", z3.Implies(self.loc[d][m], self.new[m])))
            self.soft.append((z3.Not(self.new[m]), costs.fresh_module))

        def invert(d1, d2):
            if (d1, d2) not in self.inv:
                self.inv[(d1, d2)] = z3.Bool(f"inv|{d1[0]}:{d1[1]}->{d2[0]}:{d2[1]}", self.ctx)
                self.soft.append((z3.Not(self.inv[(d1, d2)]), costs.invert))
            return self.inv[(d1, d2)]

        for d1 in sorted(refs):
            for d2 in sorted(refs[d1]):
                if d2 not in self.loc:
                    continue
                invertible = defs[d1] == "class" and defs[d2] == "class" and d1[0] != d2[0]
                for s, t in sorted(forb):
                    for m1 in by_role[s]:
                        if m1 in root:
                            continue
                        for m2 in by_role[t]:
                            lits = [z3.Not(self.loc[d1][m1]), z3.Not(self.loc[d2][m2])]
                            if invertible:
                                lits.append(invert(d1, d2))
                            self.hard.append((f"rule_L1_{s}_not_{t}", z3.Or(lits)))
                if level >= 2:
                    for r in rules.conditional_rules:
                        for c in sorted(c for c, ps in props.items() if r.property_name in ps and c in self.loc):
                            for m1 in by_role[r.source_role]:
                                for m2 in by_role[r.target_role]:
                                    lits = [z3.Not(self.loc[c][m1]), z3.Not(self.loc[d1][m1]), z3.Not(self.loc[d2][m2])]
                                    if invertible:
                                        lits.append(invert(d1, d2))
                                    self.hard.append((f"rule_{r.rule_id}", z3.Or(lits)))
        if level >= 3:
            for (m, c), n in sorted(cbo.items()):
                if n <= threshold:
                    continue
                lits = [invert((m, c), d2) for d2 in sorted(refs.get((m, c), ())) if defs.get(d2) == "class" and d2[0] != m]
                need = n - threshold
                self.hard.append((f"rule_L3_CBO{threshold}_{c}", z3.PbGe([(v, 1) for v in lits], need) if lits else z3.BoolVal(False, self.ctx)))
        self.n_clauses = sum(1 for g, _ in self.hard if g != "legality")
        self.n_bool = sum(len(v) for v in self.loc.values()) + len(self.new) + len(self.inv)


def plan(pattern, level, modules, roots, defs, refs, props, cbo=None, costs=Costs(),
         threshold=THRESHOLD, timeout_ms=60_000, seed=0, only_rule: str | None = None) -> Plan:
    """modules: {name: role}; roots: root module names; defs/refs from
    def_graph; props from class_props; cbo: {(module, class): cbo}.
    ``only_rule``: keep the clauses of that one checker rule (plus legality)
    and drop every other rule: the one-rule-at-a-time greedy baseline."""
    z3.set_param("smt.random_seed", seed)
    z3.set_param("sat.random_seed", seed)
    enc = _Encoding(pattern, level, modules, roots, defs, refs, props, cbo or {}, costs, threshold)
    if only_rule is not None:
        # checker names L2 rules per module (rule_<id>_<module>); the encoding groups them per rule
        enc.hard = [(g, c) for g, c in enc.hard if g == "legality" or only_rule == g or only_rule.startswith(g + "_")]
    opt = z3.Optimize(ctx=enc.ctx)
    opt.set("priority", "lex")
    opt.set("timeout", timeout_ms)
    for _, c in enc.hard:
        opt.add(c)
    for c, w in enc.soft:
        opt.add_soft(c, w, "cost")
    t0 = time.perf_counter()
    res = opt.check()
    out = Plan(status=str(res), solve_seconds=time.perf_counter() - t0,
               n_bool=enc.n_bool, n_clauses=enc.n_clauses, _mods=enc.mods)
    if res == z3.unsat:
        out.unsat_core = _minimal_core(enc)
        return out
    if res != z3.sat:
        return out
    mdl = opt.model()
    true = lambda v: z3.is_true(mdl.eval(v, model_completion=True))  # noqa: E731
    where = {d: next(m for m in sorted(enc.mods) if true(enc.loc[d][m])) for d in enc.loc}
    out.moves = [(d, d[0], where[d]) for d in sorted(where) if where[d] != d[0]]
    out.inverts = sorted(k for k, v in enc.inv.items() if true(v))
    out.new_modules = [m for m in enc.new_mods if true(enc.new[m])]
    out.cost = (costs.move * len(out.moves) + costs.fresh_module * len(out.new_modules)
                + costs.invert * len(out.inverts))
    out._where = where
    return out


def _minimal_core(enc: _Encoding) -> list[str]:
    """Hard constraints only, tracked per rule group, shrunk by deletion
    (Z3 cores are not minimal by default; same loop as the guardrail)."""
    groups = defaultdict(list)
    for g, c in enc.hard:
        groups[g].append(c)

    def unsat_with(names):
        s = z3.Solver(ctx=enc.ctx)
        s.set(unsat_core=True)
        for g in names:
            s.assert_and_track(z3.And(groups[g]), g)
        if s.check() != z3.unsat:
            return False, set()
        return True, {str(c) for c in s.unsat_core()}

    is_unsat, core = unsat_with(sorted(groups))
    if not is_unsat:
        return []
    changed = True
    while changed:
        changed = False
        for name in sorted(core):
            trial = core - {name}
            if not trial:
                break
            ok, smaller = unsat_with(sorted(trial))
            if ok:
                core, changed = smaller, True
                break
    return sorted(core)


def predicted_graph(p: Plan, pattern, refs, props, cbo_by_class) -> DependencyGraph:
    """The module graph the plan promises, for verify() and plan fidelity."""
    g = DependencyGraph(pattern=pattern)
    for m in set(p._where.values()):
        g.modules[m] = ModuleNode(name=m, role=p._mods[m])
    for c, ps in props.items():
        if c in p._where:
            g.modules[p._where[c]].properties |= ps
    inv = set(p.inverts)
    for d1, tg in refs.items():
        for d2 in tg:
            if d2 not in p._where or (d1, d2) in inv:
                continue
            a, b = p._where[d1], p._where[d2]
            if a != b:
                g.edges[(a, b)] = g.edges.get((a, b), 0) + 1
    g.cbo = {c: n - sum(1 for (d1, _) in inv if d1[1] == c) for c, n in cbo_by_class.items()}
    return g


def verify(p: Plan, pattern, level, refs, props, cbo_by_class) -> tuple[bool, bool]:
    """(Z3 checker verdict, labeller verdict) on the predicted graph."""
    g = predicted_graph(p, pattern, refs, props, cbo_by_class)
    rules = rules_for(pattern)
    return (SymbolicGuardrail(rules).check(g, level, THRESHOLD).valid,
            GroundTruthLabeller(rules).label(g, level, THRESHOLD).valid)


def plan_sources(sources, pattern, level, costs=Costs(), seed=0, only_rule=None) -> tuple[Plan, tuple[bool, bool]]:
    """Plan a program given as {path: code} and verify the predicted graph."""
    g = check(sources, pattern, level).graph
    modules = {m: n.role for m, n in g.modules.items()}
    rules = rules_for(pattern)
    roots = {m for m in modules if _is_root(rules, m)}
    defs, refs = def_graph(sources)
    props = class_props(sources)
    cbo = {(g.class_module[c], c): n for c, n in g.cbo.items() if c in g.class_module}
    p = plan(pattern, level, modules, roots, defs, refs, props, cbo, costs, seed=seed, only_rule=only_rule)
    ok = verify(p, pattern, level, refs, props, g.cbo) if p.status == "sat" else (False, False)
    return p, ok


def plan_sample(sample, costs=Costs(), seed=0) -> tuple[Plan, tuple[bool, bool]]:
    """Plan one benchmark sample and verify the predicted graph."""
    return plan_sources(sample.sources, sample.pattern, sample.level, costs, seed)
