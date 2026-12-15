"""Seeded-instance operators, greedy baseline and behaviour oracle ($0)."""

from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples
from repair.greedy import greedy_repair
from repair.loop import check, imports_cleanly
from repair.oracle import differential_run
from repair.planner import plan_sources
from repair.seeding import inject_cbo, inject_forbidden_ref, inject_infeasible, inject_interacting

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"


@pytest.fixture(scope="module")
def clean():
    return [s for s in load_samples(BENCH) if check(s.sources, s.pattern, s.level).z3_valid]


def _first(clean, op, pred=lambda s: True, **kw):
    for s in clean:
        if not pred(s):
            continue
        r = op(s, random.Random(0), **kw)
        if not isinstance(r, str):
            return s, r
    raise AssertionError(f"{op.__name__} applied to no clean program")


def test_forbidden_ref_is_one_invert(clean):
    s, r = _first(clean, inject_forbidden_ref)
    st = check(r.sources, s.pattern, r.level)
    assert st.parsed and not st.z3_valid and any(v.startswith("rule_L1_") for v in st.violated_rules)
    p, (vz, vl) = plan_sources(r.sources, s.pattern, r.level)
    assert p.status == "sat" and len(p.inverts) == 1 and p.cost == r.expected["cost_upper_bound"] == 5 and vz and vl
    assert imports_cleanly(r.sources)


def test_infeasible_is_certified(clean):
    s, r = _first(clean, inject_infeasible)
    assert not check(r.sources, s.pattern, r.level).z3_valid
    p, _ = plan_sources(r.sources, s.pattern, r.level)
    assert p.status == "unsat" and p.unsat_core and any(c.startswith("rule_L1_") for c in p.unsat_core)


def test_cbo_needs_the_predicted_inverts(clean):
    s, r = _first(clean, inject_cbo)
    st = check(r.sources, s.pattern, 3)
    assert any("L3_CBO" in v for v in st.violated_rules)
    p, _ = plan_sources(r.sources, s.pattern, 3)
    assert p.status == "sat" and len(p.inverts) == r.expected["min_inverts"] and p.cost == r.expected["cost_upper_bound"]


def test_interacting_beats_greedy_on_some_seed(clean):
    # Clean Architecture: the L2 rule sorts before the L1 rule, so a one-rule
    # greedy may move the property carrier first and then still move the
    # wiring functions; the planner moves the functions once.
    worse = []
    for seed in range(3):
        s, r = _first(clean, inject_interacting, lambda s: s.pattern == "clean_architecture" and s.level >= 2, k=2 + seed)
        p, _ = plan_sources(r.sources, s.pattern, r.level)
        g = greedy_repair(r.sources, s.pattern, r.level)
        assert p.status == "sat" and p.cost <= r.expected["cost_upper_bound"]
        worse.append(g["cost"] > p.cost or bool(g["new_violations"]))
    assert any(worse), worse


def test_oracle_detects_changed_output():
    prog = {"presentation_main.py": "def main():\n    print('hello', 0x1f)\n\n\nif __name__ == '__main__':\n    main()\n"}
    assert differential_run(prog, dict(prog))["same"] is True
    changed = {"presentation_main.py": prog["presentation_main.py"].replace("hello", "bye")}
    assert differential_run(prog, changed)["same"] is False
    assert differential_run({"domain_x.py": "class A:\n    pass\n"}, {})["same"] is None


def test_fanout_needs_two_inverts(clean):
    from repair.seeding import inject_fanout
    s, r = _first(clean, inject_fanout)
    st = check(r.sources, s.pattern, r.level)
    assert st.parsed and sum(v.startswith("rule_L1_") for v in st.violated_rules) == 2
    p, (vz, vl) = plan_sources(r.sources, s.pattern, r.level)
    assert p.status == "sat" and len(p.inverts) == 2 and p.cost == 10 and not p.moves and vz and vl
    assert imports_cleanly(r.sources)


def test_cbo_local_is_certified_infeasible(clean):
    from repair.seeding import inject_cbo_local
    s, r = _first(clean, inject_cbo_local)
    st = check(r.sources, s.pattern, 3)
    assert any("L3_CBO" in v for v in st.violated_rules) and imports_cleanly(r.sources)
    p, _ = plan_sources(r.sources, s.pattern, 3)
    cls = r.params["class"].split(":")[1]
    assert p.status == "unsat" and f"rule_L3_CBO9_{cls}" in p.unsat_core


def test_greedy_orderings_bracket_first(clean):
    from repair.greedy import greedy_orderings
    s, r = _first(clean, inject_interacting, lambda s: s.pattern == "clean_architecture" and s.level >= 2, k=2)
    g = greedy_orderings(r.sources, s.pattern, r.level)
    assert g["n_orders"] >= 2
    assert g["best"]["cost"] <= g["first"]["cost"] <= g["worst"]["cost"]


def test_oracle_follows_a_moved_entry_point():
    from repair.oracle import differential_run
    before = {"presentation_api.py": "def run():\n    print('hi')\n\nif __name__ == '__main__':\n    run()\n"}
    after = {"presentation_api.py": "def run():\n    print('hi')\n", "presentation_main.py": "import presentation_api\n\nif __name__ == '__main__':\n    presentation_api.run()\n"}
    assert differential_run(before, after)["same"] is True
    assert differential_run(before, {"presentation_api.py": "def run():\n    print('hi')\n"})["same"] is False
