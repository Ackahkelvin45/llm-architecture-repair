"""Repair loop: offline checks with mock repairers ($0).

Pins the four things the RQ4 analysis depends on: a genuine fix counts as
a valid repair, deleting the offending code does NOT, the arms' feedback
differs only in specificity, and the start set is the 58 exception-aware
violations.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import Sample, load_samples
from neural.llm_client import MockClient
from neural.prompts import render_sources
from repair.loop import check, feedback_for, run_episode, violating_samples
from rules.spec import CLEAN_ARCHITECTURE

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"

ENTITY = '''class Order:
    """An order."""

    def total(self):
        return 42
'''
STORE = '''class DatabaseStore:
    """Persistence."""

    def save(self, item):
        return True
'''
BAD = {
    "domain_entity.py": "import infrastructure_store\n\n" + ENTITY,
    "infrastructure_store.py": STORE,
    "application_service.py": "import domain_entity\n\nclass OrderService:\n    \"\"\"Logic.\"\"\"\n\n    def place(self):\n        return domain_entity.Order().total()\n",
}
SAMPLE = Sample("t-ca-l1", CLEAN_ARCHITECTURE, 1, True, "test", BAD)


def _repairer(sources: dict[str, str]) -> MockClient:
    return MockClient("mock", lambda system, prompt: render_sources(sources))


def test_genuine_fix_is_valid_repair():
    fixed = dict(BAD, **{"domain_entity.py": ENTITY})
    record = run_episode(SAMPLE, "solver_edge", 0, _repairer(fixed))
    assert record["rounds_used"] == 1
    assert record["z3_valid"] and record["labeller_agrees"]
    assert record["valid_repair"], record["preservation"]


def test_deleting_the_offender_is_gaming_not_repair():
    gamed = {k: v for k, v in BAD.items() if k != "domain_entity.py"}
    record = run_episode(SAMPLE, "bare", 0, _repairer(gamed))
    assert record["z3_valid"]  # the solver alone is fooled ...
    assert not record["valid_repair"]  # ... the preservation checks are not
    assert record["preservation"]["classes_kept"] is False


def test_stubbing_is_gaming():
    stubbed = dict(BAD, **{"domain_entity.py": ENTITY.replace("return 42", "pass")})
    record = run_episode(SAMPLE, "bare", 0, _repairer(stubbed))
    assert record["z3_valid"] and not record["valid_repair"]
    assert record["preservation"]["no_new_stubs"] is False


def test_unparseable_reply_keeps_program_and_uses_all_rounds():
    record = run_episode(SAMPLE, "solver_rule", 0, MockClient("mock", lambda s, p: "no code here"))
    assert record["rounds_used"] == 3
    assert not record["z3_valid"]
    assert record["rounds"][1]["feedback"].startswith("The program could not be parsed")


def test_feedback_specificity_gradient():
    status = check(BAD, CLEAN_ARCHITECTURE, 1)
    judge = MockClient("mock-judge", lambda s, p: "VIOLATION\ndomain imports infrastructure")
    bare, _ = feedback_for("bare", status, SAMPLE, None)
    rule, _ = feedback_for("solver_rule", status, SAMPLE, None)
    edge, _ = feedback_for("solver_edge", status, SAMPLE, None)
    critique, call = feedback_for("judge", status, SAMPLE, judge)
    assert "domain must not import infrastructure" in rule and "offending" not in rule
    assert "offending import: domain_entity imports infrastructure_store" in edge
    assert "domain" not in bare
    assert "domain imports infrastructure" in critique and call["model_string"] == "mock-judge"


def test_start_set_is_the_58_exception_aware_violations():
    start = violating_samples(load_samples(BENCH))
    assert len(start) == 58
    # every start program yields non-empty solver feedback with an offending edge or class
    for s in start:
        edge, _ = feedback_for("solver_edge", check(s.sources, s.pattern, s.level), s, None)
        assert "offending" in edge, s.sample_id


def test_renaming_into_composition_root_is_gaming():
    laundered = {k: v for k, v in BAD.items() if k != "domain_entity.py"}
    laundered["domain_main.py"] = BAD["domain_entity.py"]
    laundered["application_service.py"] = BAD["application_service.py"].replace("domain_entity", "domain_main")
    record = run_episode(SAMPLE, "bare", 0, _repairer(laundered))
    assert record["z3_valid"] and not record["valid_repair"]
    assert record["preservation"]["no_root_laundering"] is False
    assert record["preservation"]["classes_kept"] is True  # only the new check catches it


def test_rerole_into_target_layer_is_laundering():
    # renaming domain_entity.py -> infrastructure_entity.py makes the rules
    # pass (infrastructure may import infrastructure) without any repair
    laundered = {k: v for k, v in BAD.items() if k != "domain_entity.py"}
    laundered["infrastructure_entity.py"] = BAD["domain_entity.py"]
    laundered["application_service.py"] = BAD["application_service.py"].replace("domain_entity", "infrastructure_entity")
    record = run_episode(SAMPLE, "bare", 0, _repairer(laundered))
    assert record["z3_valid"] and not record["valid_repair"]
    assert record["preservation"]["roles_kept"] is False
    assert record["preservation"]["classes_kept"] is True


def test_wiring_function_into_root_keeps_roles():
    # the sanctioned repair: a wiring FUNCTION leaves presentation_api for a
    # composition root; classes stay where they were
    api = 'class Api:\n    """Api."""\n\n    def run(self):\n        return 1\n'
    before = {"presentation_api.py": api + "\nimport infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n",
              "infrastructure_store.py": STORE}
    after = {"presentation_api.py": api, "infrastructure_store.py": STORE,
             "presentation_main.py": "import infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n"}
    record = run_episode(Sample("t", CLEAN_ARCHITECTURE, 1, True, "t", before), "bare", 0, _repairer(after))
    assert record["valid_repair"], record["preservation"]


def test_import_check_is_order_independent():
    from repair.loop import imports_cleanly
    # importing y first succeeds, importing x first raises ImportError; the
    # old single-interpreter check passed or failed with dict order
    y = "from presentation_x import X\n"
    x = "import presentation_y\n\nclass X:\n    pass\n"
    assert imports_cleanly({"presentation_y.py": y, "presentation_x.py": x}) is False
    assert imports_cleanly({"presentation_x.py": x, "presentation_y.py": y}) is False


def test_protocol_methods_are_not_stubs():
    from repair.loop import inventory
    src = {"application_port.py": "from typing import Protocol\n\nclass RepoPort(Protocol):\n    def save(self, item): ...\n    def load(self, key): ...\n"}
    assert inventory(src, CLEAN_ARCHITECTURE).stubs == 0


def test_oracle_normalises_32_hex_tokens():
    from repair import oracle
    text = "session 3f2a9c8e1b7d4e6f0a1b2c3d4e5f6a7b ok"
    out = text
    for rx, rep in oracle._NORM:
        out = rx.sub(rep, out)
    assert "<hex32>" in out and "3f2a9c8e" not in out


def test_solver_guard_continues_until_guards_hold():
    """Round 1 deletes the offender (Z3 clean, guards fail); solver_guard must
    go on, name the deleted class, and accept the genuine fix in round 2.
    solver_keep keeps the Z3-only stopping rule and stops after round 1."""
    gamed = {k: v for k, v in BAD.items() if k != "domain_entity.py"}
    gamed["application_service.py"] = "class OrderService:\n    \"\"\"Logic.\"\"\"\n\n    def place(self):\n        return 42\n"
    fixed = dict(BAD, **{"domain_entity.py": ENTITY})
    replies = iter([gamed, fixed])
    seen = []

    def reply(system, prompt):
        seen.append(prompt)
        return render_sources(next(replies))

    record = run_episode(SAMPLE, "solver_guard", 0, MockClient("mock", reply))
    assert record["rounds_used"] == 2 and record["valid_repair"], record["preservation"]
    assert "classes: DatabaseStore, Order, OrderService" in seen[0]
    assert "deleted classes: Order" in seen[1]
    stop = run_episode(SAMPLE, "solver_keep", 0, _repairer(gamed))
    assert stop["rounds_used"] == 1 and not stop["valid_repair"]
