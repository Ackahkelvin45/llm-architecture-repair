"""Composition-root exception: both rule implementations honour it and agree.

The frozen-benchmark test pins the exception-aware relabelling to the
original study's sensitivity analysis: 84 violations under the strict
reading, 58 under the exception, labeller and Z3 agreeing on every sample.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples
from extractor.ast_extractor import ASTDependencyExtractor
from labeller.ground_truth import GroundTruthLabeller
from rules.spec import CBO_THRESHOLDS, CLEAN_ARCHITECTURE, RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"

STORE = "class DatabaseStore:\n    def save(self, item):\n        return True\n"


def _verdicts(sources: dict[str, str], composition_root: bool) -> tuple[bool, bool]:
    rules = RuleSet.for_pattern(CLEAN_ARCHITECTURE, composition_root=composition_root)
    graph = ASTDependencyExtractor(CLEAN_ARCHITECTURE).extract(sources)
    label = GroundTruthLabeller(rules).label(graph, level=1)
    verdict = SymbolicGuardrail(rules).check(graph, level=1)
    return label.valid, verdict.valid


def test_wiring_module_exempt_only_under_exception():
    sources = {
        "presentation_main.py": "import infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n",
        "infrastructure_store.py": STORE,
    }
    assert _verdicts(sources, composition_root=False) == (False, False)
    assert _verdicts(sources, composition_root=True) == (True, True)


def test_domain_prefix_is_not_a_composition_root():
    # "domain" contains "main" as a substring; only whole tokens after the
    # role prefix count, so this stays a violation.
    sources = {
        "domain_entity.py": "import infrastructure_store\n\nclass Order:\n    pass\n",
        "infrastructure_store.py": STORE,
    }
    assert _verdicts(sources, composition_root=True) == (False, False)


def test_frozen_benchmark_relabelling():
    samples = load_samples(BENCH)
    assert len(samples) == 180
    counts = {}
    for composition_root in (False, True):
        violations = 0
        for s in samples:
            rules = RuleSet.for_pattern(s.pattern, composition_root=composition_root)
            graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
            label = GroundTruthLabeller(rules).label(graph, s.level, CBO_THRESHOLDS[0])
            verdict = SymbolicGuardrail(rules).check(graph, s.level, CBO_THRESHOLDS[0])
            assert label.valid == verdict.valid, s.sample_id
            violations += not label.valid
        counts[composition_root] = violations
    assert counts == {False: 84, True: 58}
