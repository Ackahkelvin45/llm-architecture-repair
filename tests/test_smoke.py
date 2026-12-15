"""Smoke test: the two independent rule implementations must agree.

This is the differential test in miniature — a hand-built Clean
Architecture sample with a known violation, checked against both the
imperative labeller and the declarative Z3 guardrail.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extractor.ast_extractor import ASTDependencyExtractor
from labeller.ground_truth import GroundTruthLabeller
from rules.spec import RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail

# A Clean Architecture sample that violates Level 1: presentation imports
# the infrastructure (database) layer directly.
VIOLATING_SOURCES = {
    "presentation_api.py": """
import infrastructure_store

class PresentationAPI:
    def handle(self, request):
        return infrastructure_store.save(request)
""",
    "infrastructure_store.py": """
class DatabaseStore:
    def save(self, item):
        return True
""",
    "application_service.py": """
class OrderService:
    def place(self, order):
        return order
""",
}

# Same shape, but the presentation layer goes through the application layer.
VALID_SOURCES = {
    "presentation_api.py": """
import application_service

class PresentationAPI:
    def __init__(self, service):
        self.service = service

    def handle(self, request):
        return self.service.place(request)
""",
    "application_service.py": """
import infrastructure_store

class OrderService:
    def __init__(self, store):
        self.store = store

    def place(self, order):
        return self.store.save(order)
""",
    "infrastructure_store.py": """
class DatabaseStore:
    def save(self, item):
        return True
""",
}


def check(name: str, sources: dict[str, str], expect_valid: bool) -> bool:
    rule_set = RuleSet.for_pattern("clean_architecture")
    graph = ASTDependencyExtractor("clean_architecture").extract(sources)
    label = GroundTruthLabeller(rule_set).label(graph, level=1)
    verdict = SymbolicGuardrail(rule_set).check(graph, level=1)
    ok = label.valid == verdict.valid == expect_valid
    status = "PASS" if ok else "FAIL"
    print(
        f"[{status}] {name}: labeller={label.valid} symbolic={verdict.valid} "
        f"expected={expect_valid}"
    )
    if not ok:
        print(f"  labeller violations: {[v.rule_id for v in label.violations]}")
        print(f"  unsat core: {verdict.unsat_core}")
    return ok


if __name__ == "__main__":
    results = [
        check("violating sample", VIOLATING_SOURCES, expect_valid=False),
        check("valid sample", VALID_SOURCES, expect_valid=True),
    ]
    sys.exit(0 if all(results) else 1)

def test_parse_files_splits_multi_file_block():
    """One fenced block holding several '# name.py' modules (the 2026-10-09 defect)."""
    from benchmark.generation import GenerationRunner, IntakeValidator
    raw = "```python\n# core_entity.py\nclass E:\n    pass\n\n\n# ports_repository.py\n# see core_entity.py for E\nfrom core_entity import E\n\n# core_service.py\nclass UserService:\n    pass\n```\n"
    files = GenerationRunner._parse_files(raw)
    assert sorted(files) == ["core_entity.py", "core_service.py", "ports_repository.py"]
    assert "# see core_entity.py" in files["ports_repository.py"]  # a mention mid-file is not a boundary
    single = {"core_entity.py": "from core_entity import E\nfrom ports_repository import R\nclass UserService: pass\n"}
    issues = IntakeValidator("hexagonal", 1, True).validate(single).issues
    assert any("imports itself" in i for i in issues) and any("not a module" in i for i in issues)
