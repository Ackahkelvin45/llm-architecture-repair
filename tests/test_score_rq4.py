"""Known-answer checks for the RQ4 scorer's pure functions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from score_rq4 import a12, cochran_q, footprint, holm, mcnemar


def test_footprint_counts_changed_lines_modules_and_new_files():
    before = {"a.py": "x = 1\ny = 2\n", "b.py": "z = 3\n"}
    after = {"a.py": "x = 1\ny = 3\n", "b.py": "z = 3\n", "c.py": "w = 4\n"}
    assert footprint(before, after) == {"lines": 3, "modules": 2, "new_modules": 1}


def test_mcnemar_exact_on_discordant_pairs():
    a = [True] * 8 + [False] * 2
    b = [False] * 8 + [True] * 2
    r = mcnemar(a, b)
    assert (r["a_only"], r["b_only"]) == (8, 2) and abs(r["p"] - 0.109375) < 1e-6
    assert mcnemar([True, True], [True, True])["p"] == 1.0


def test_holm_is_monotone_and_bounded():
    h = holm({"x": 0.01, "y": 0.04, "z": 0.03})
    assert h == {"x": 0.03, "z": 0.06, "y": 0.06}


def test_a12_and_cochran():
    assert a12([1, 2, 3], [4, 5, 6]) == 0.0 and a12([5], [5]) == 0.5
    assert cochran_q([[True, True, False], [True, True, False]])["p"] == 1.0
    assert cochran_q([[True] * 6, [False] * 6])["p"] < 0.05
