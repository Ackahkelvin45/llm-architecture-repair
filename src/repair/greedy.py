"""Greedy one-rule-at-a-time repair: the baseline the planner is compared
against. Take the first violated rule, apply the cheapest single legal
operation set that clears THAT rule (the planner restricted to it), execute,
re-check, repeat. Records cost, iterations, new violations it introduced
along the way, and whether it ended valid.
"""

from __future__ import annotations

import itertools
import random

from repair.executor import execute
from repair.loop import check
from repair.planner import Costs, plan_sources

MAX_ITER = 6


def greedy_repair(sources: dict[str, str], pattern: str, level: int, costs=Costs(), max_iter=MAX_ITER,
                  order: list[str] | None = None) -> dict:
    """``order``: rule names to prefer, in priority; default = sorted names
    ("first"). A rule not in ``order`` (e.g. one greedy itself introduced)
    falls back to sorted order."""
    cur = dict(sources)
    st = check(cur, pattern, level)
    base = set(st.violated_rules)
    pref = {r: i for i, r in enumerate(order or [])}
    new_seen: set[str] = set()
    steps = []
    cost = 0
    stop = None
    for _ in range(max_iter):
        if st.z3_valid:
            break
        first = sorted(st.violated_rules, key=lambda r: (pref.get(r, len(pref)), r))[0]
        p, _ = plan_sources(cur, pattern, level, costs, only_rule=first)
        if p.status != "sat":
            stop = f"{first}: {p.status}"
            break
        r = execute(cur, p, pattern, level)
        if not r.applied:
            stop = f"{first}: execution failed ({r.failed[0][1] if r.failed else 'nothing applied'})"
            break
        cost += p.cost
        cur = r.sources
        st = check(cur, pattern, level)
        new = set(st.violated_rules) - base - new_seen
        new_seen |= new
        steps.append({"rule": first, "cost": p.cost, "moves": len(p.moves), "inverts": len(p.inverts),
                      "failed_ops": len(r.failed), "new_violations": sorted(new)})
    return {
        "iterations": len(steps),
        "cost": cost,
        "new_violations": sorted(new_seen),
        "valid": st.z3_valid and st.labeller_valid,
        "stopped": stop,
        "order": order,
        "steps": steps,
        "sources": cur,
    }


MAX_ORDERS = 24


def greedy_orderings(sources, pattern, level, costs=Costs(), seed=0) -> dict:
    """Greedy under its first / best / worst rule ordering, so a planner win
    cannot be dismissed as an artefact of alphabetical rule names. Enumerates
    permutations of the initially violated rule names (all of them up to
    MAX_ORDERS, else MAX_ORDERS sampled with a fixed seed); best/worst rank
    by (invalid first, then cost). Execution-based like greedy_repair."""
    names = sorted(set(check(sources, pattern, level).violated_rules))
    perms = list(itertools.islice(itertools.permutations(names), MAX_ORDERS + 1))
    if len(perms) > MAX_ORDERS:
        rnd = random.Random(seed)
        perms = [tuple(names)] + [tuple(rnd.sample(names, len(names))) for _ in range(MAX_ORDERS - 1)]  # keep 'first'
    runs = {}
    for perm in perms:
        key = tuple(perm)
        runs[key] = greedy_repair(sources, pattern, level, costs, order=list(perm))
    rank = lambda r: (not r["valid"], r["cost"])  # noqa: E731
    first = runs[tuple(names)]
    best = min(runs.values(), key=rank)
    worst = max(runs.values(), key=rank)
    strip = lambda r: {k: v for k, v in r.items() if k not in ("sources", "steps")}  # noqa: E731
    n_tie = sum(1 for r in runs.values() if r["valid"] and r["cost"] == best["cost"])  # orders reaching the best cost
    return {"n_orders": len(runs), "n_tie_best": n_tie, "first": strip(first), "best": strip(best), "worst": strip(worst)}
