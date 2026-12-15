"""CBO under the dependency-inversion reading (RQ4): interface targets are
not counted; the default reading keeps RQ1-RQ3 raw values identical."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import load_samples
from extractor.ast_extractor import ASTDependencyExtractor

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"

PEERS = "".join(f"class P{i}:\n    pass\n\n\n" for i in range(9))
PROG = {
    "domain_peers.py": PEERS + "from typing import Protocol\nfrom abc import ABC\n\n\nclass PortA(Protocol):\n    def a(self): ...\n\n\nclass PortB(ABC):\n    pass\n",
    "domain_hub.py": "from domain_peers import " + ", ".join(f"P{i}" for i in range(9)) + ", PortA, PortB\n\n\nclass Hub:\n    def use(self, "
                     + ", ".join(f"x{i}: P{i}" for i in range(9)) + ", a: PortA, b: PortB):\n        return 0\n",
}


def test_interfaces_excluded_only_under_rq4_reading():
    assert ASTDependencyExtractor("clean_architecture").extract(PROG).cbo["Hub"] == 11
    assert ASTDependencyExtractor("clean_architecture", count_interfaces=False).extract(PROG).cbo["Hub"] == 9


def test_default_reading_unchanged_and_no_verdict_flips():
    # raw values under the default are the RQ1-RQ3 record; under the RQ4
    # reading values may drop but no class may cross either threshold
    for s in load_samples(BENCH):
        old = ASTDependencyExtractor(s.pattern).extract(s.sources).cbo
        new = ASTDependencyExtractor(s.pattern, count_interfaces=False).extract(s.sources).cbo
        assert set(old) == set(new)
        for c in old:
            assert new[c] <= old[c], (s.sample_id, c)
            for n in (9, 14):
                assert (old[c] > n) == (new[c] > n), (s.sample_id, c, old[c], new[c])
