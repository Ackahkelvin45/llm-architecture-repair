"""Known-answer tests for the repair planner.

Encoding bugs do not crash; they return plausible-looking plans. The only
safe check is a case whose optimal plan is known in advance.
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import Sample, load_samples
from repair.loop import violating_samples
from repair.planner import plan_sample
from rules.spec import CLEAN_ARCHITECTURE

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
STORE = 'class DatabaseStore:\n    """Persistence."""\n\n    def save(self, item):\n        return True\n'
API = 'class Api:\n    """Api."""\n\n    def run(self):\n        return 1\n'


def _sample(sources, level=1):
    return Sample("t", CLEAN_ARCHITECTURE, level, True, "t", sources)


def test_wiring_function_moves_to_fresh_root():
    p, ok = plan_sample(_sample({
        "presentation_api.py": API + "\nimport infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n",
        "infrastructure_store.py": STORE,
    }))
    assert p.status == "sat" and ok == (True, True)
    assert p.moves == [(("presentation_api", "build"), "presentation_api", "presentation_main")]
    assert p.new_modules == ["presentation_main"] and p.inverts == [] and p.cost == 3


def test_transactional_service_holding_infrastructure_class_is_inverted():
    # application -> infrastructure is legal at L1; the L2 rule CA-L2-1 forbids
    # it for a class declaring 'transactional'. No same-role move helps.
    p, ok = plan_sample(_sample({
        "application_service.py": "from infrastructure_store import DatabaseStore\n\nclass OrderService:\n    \"\"\"Logic.\n\n    properties: transactional\n    \"\"\"\n\n    def __init__(self):\n        self.store = DatabaseStore()\n",
        "infrastructure_store.py": STORE,
    }, level=2))
    assert p.status == "sat" and ok == (True, True)
    assert p.moves == [] and p.cost == 5
    assert p.inverts == [(("application_service", "OrderService"), ("infrastructure_store", "DatabaseStore"))]


def test_class_is_never_laundered_across_roles():
    p, ok = plan_sample(_sample({
        "domain_entity.py": "import infrastructure_store\n\nclass Order:\n    \"\"\"Order.\"\"\"\n\n    def save(self):\n        return infrastructure_store.DatabaseStore().save(self)\n",
        "infrastructure_store.py": STORE,
        "infrastructure_other.py": "class Other:\n    \"\"\"Other.\"\"\"\n",
    }))
    assert p.status == "sat" and ok == (True, True)
    assert p.moves == [] and len(p.inverts) == 1 and p.cost == 5


def _cbo_program(n_other: int, n_infra: int):
    """Domain class coupled to n_other domain classes (legal, not invertible
    across modules) and n_infra infrastructure classes (forbidden, invertible)."""
    others = "\n".join(f'class D{i}:\n    """d."""\n' for i in range(n_other))
    infra = "\n".join(f'class I{i}:\n    """i."""\n' for i in range(n_infra))
    body = "\n".join(f"        self.d{i} = D{i}()" for i in range(n_other))
    body += "\n" + "\n".join(f"        self.i{i} = infrastructure_store.I{i}()" for i in range(n_infra))
    return {
        "domain_entity.py": f"import infrastructure_store\n{others}\n\nclass Hub:\n    \"\"\"hub.\"\"\"\n\n    def __init__(self):\n{body}\n",
        "infrastructure_store.py": infra,
    }


def test_cbo_cap_needs_enough_inverts():
    # 8 local + 3 infrastructure refs: the 3 forbidden refs must be inverted
    # anyway (L1); CBO ends <= 9 either way
    p, ok = plan_sample(_sample(_cbo_program(8, 3), level=3))
    assert p.status == "sat" and ok == (True, True) and len(p.inverts) == 3
    # 11 local + 1 infrastructure: CBO >= 11 needs >= 2 inverts but only the
    # one cross-module class ref is invertible -> no plan, certified
    p, _ = plan_sample(_sample(_cbo_program(11, 1), level=3))
    assert p.status == "unsat"
    assert p.unsat_core == ["rule_L3_CBO9_Hub"]


def test_frozen_benchmark_layer_locked():
    samples = violating_samples(load_samples(BENCH))
    assert len(samples) == 58
    plans = {s.sample_id: plan_sample(s) for s in samples}
    # one program has a ports CLASS calling an adapters FUNCTION: not
    # invertible (class->class only) and no same-role move helps, so the
    # planner certifies that no legitimate v1 repair exists
    unsat = {k: p.unsat_core for k, (p, _) in plans.items() if p.status != "sat"}
    assert unsat == {"deepseek-hexagonal-L2-stated-003": ["legality", "rule_L1_ports_not_adapters"]}
    plans = list(plans.values())
    assert sum(ok == (True, True) for _, ok in plans) == 57
    times = [p.solve_seconds for p, _ in plans]
    assert statistics.median(times) < 0.1, times
    # The feasibility prototype reported 44 INVERT / 14 fresh-root because it
    # also "inverted" function references (build_app -> Store), which has no
    # interface-based realisation; v1 inverts class->class only, so those
    # four programs extract the wiring function to a root instead.
    uses_invert = sum(bool(p.inverts) for p, _ in plans)
    fresh_root = sum(any(m.endswith("_main") for m in p.new_modules) for p, _ in plans)
    assert (uses_invert, fresh_root) == (39, 18), (uses_invert, fresh_root)


def test_planning_is_deterministic():
    s = violating_samples(load_samples(BENCH))[0]
    a, _ = plan_sample(s)
    b, _ = plan_sample(s)
    assert (a.moves, a.inverts, a.new_modules, a.cost) == (b.moves, b.inverts, b.new_modules, b.cost)


def test_plan_does_not_depend_on_earlier_solves():
    from benchmark.generation import load_samples
    from repair.planner import plan_sample
    samples = [s for s in load_samples(ROOT / "artifacts" / "seeded-v2") if "seed-cbo" in s.sample_id][:12]
    first = [plan_sample(s)[0] for s in samples]
    again = [plan_sample(s)[0] for s in reversed(samples)][::-1]
    assert [(p.moves, p.inverts) for p in first] == [(p.moves, p.inverts) for p in again]
