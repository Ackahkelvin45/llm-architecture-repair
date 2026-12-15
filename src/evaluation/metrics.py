"""Metrics: SVR, FNR, FPR, CDI, and the pre-registered inferential procedure.

Definitions match the thesis exactly:
- Structural Validity Rate (SVR): overall accuracy.
- False Negative Rate (FNR): missed violations.
- False Positive Rate (FPR): wrongly rejected valid code.
- Constraint Decay Index (CDI): SVR(Level 3) / SVR(Level 1).

Pre-registered statistics (Chapter 3, section 3.8):
- Primary test: exact McNemar on discordant pairs, per level, pooled n=60.
- Wilson score intervals on per-level SVR.
- Percentile bootstrap (B = 10,000) on paired differences and CDI.
- Holm-Bonferroni across the pre-registered family.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np

B_BOOTSTRAP = 10_000


# ---------------------------------------------------------------------------
# Confusion counts. Verdicts are paired: every mechanism judges the SAME
# samples. ground_truth is a list of bools (True = valid); verdicts likewise.
# ---------------------------------------------------------------------------

@dataclass
class ConfusionCounts:
    """Orientation: the POSITIVE class is VIOLATION (invalid code), matching
    the thesis definitions — FNR = missed violations / actual violations,
    FPR = wrongly rejected valid code / actual valid code."""

    tp: int  # invalid (violation), judged invalid — violation caught
    fp: int  # valid, judged invalid — wrongly rejected valid code
    tn: int  # valid, judged valid
    fn: int  # invalid (violation), judged valid — missed violation


def confusion_counts(ground_truth: list[bool], verdicts: list[bool]) -> ConfusionCounts:
    """ground_truth/verdicts: True = VALID. Internally re-oriented so the
    positive class is violation."""
    assert len(ground_truth) == len(verdicts)
    tp = fp = tn = fn = 0
    for truth, verdict in zip(ground_truth, verdicts):
        invalid_truth = not truth
        invalid_verdict = not verdict
        if invalid_truth and invalid_verdict:
            tp += 1
        elif invalid_truth and not invalid_verdict:
            fn += 1
        elif not invalid_truth and invalid_verdict:
            fp += 1
        else:
            tn += 1
    return ConfusionCounts(tp=tp, fp=fp, tn=tn, fn=fn)


def svr(counts: ConfusionCounts) -> float:
    total = counts.tp + counts.fp + counts.tn + counts.fn
    return (counts.tp + counts.tn) / total if total else float("nan")


def fnr(counts: ConfusionCounts) -> float:
    """Missed violations / actual violations."""
    denom = counts.tp + counts.fn
    return counts.fn / denom if denom else float("nan")


def fpr(counts: ConfusionCounts) -> float:
    """Wrongly rejected valid code / actual valid code."""
    denom = counts.tn + counts.fp
    return counts.fp / denom if denom else float("nan")


# ---------------------------------------------------------------------------
# CDI: primary definition + pre-registered sensitivity alternatives.
# ---------------------------------------------------------------------------

def cdi_ratio(svr_l1: float, svr_l3: float) -> float | None:
    """Primary: CDI = SVR(L3) / SVR(L1). Undefined if SVR(L1) = 0 (no imputation)."""
    if svr_l1 == 0:
        return None
    return svr_l3 / svr_l1


def cdi_diff(svr_l1: float, svr_l3: float) -> float:
    """Sensitivity 1: absolute difference SVR(L1) - SVR(L3)."""
    return svr_l1 - svr_l3


def cdi_slope(svr_by_level: list[float]) -> float:
    """Sensitivity 2: OLS slope of SVR against level (uses L2; detects
    non-monotonic decay the endpoints ratio hides)."""
    levels = np.arange(1, len(svr_by_level) + 1, dtype=float)
    svrs = np.asarray(svr_by_level, dtype=float)
    if len(svrs) < 2 or np.ptp(levels) == 0:
        return float("nan")
    slope = np.polyfit(levels, svrs, 1)[0]
    return float(slope)


# ---------------------------------------------------------------------------
# Wilson score interval for a proportion.
# ---------------------------------------------------------------------------

def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


# ---------------------------------------------------------------------------
# Exact McNemar test on paired binary verdicts (discordant pairs).
# ---------------------------------------------------------------------------

def mcnemar_exact(verdict_a: list[bool], verdict_b: list[bool], truth: list[bool]) -> dict:
    """Exact binomial McNemar test comparing two mechanisms on the same samples.

    Discordant pairs: a correct / b wrong vs b correct / a wrong.
    Returns counts and the two-sided exact binomial p-value.
    """
    from scipy.stats import binomtest

    assert len(verdict_a) == len(verdict_b) == len(truth)
    correct_a_only = sum(
        1
        for va, vb, t in zip(verdict_a, verdict_b, truth)
        if (va == t) and (vb != t)
    )
    correct_b_only = sum(
        1
        for va, vb, t in zip(verdict_a, verdict_b, truth)
        if (vb == t) and (va != t)
    )
    n_discordant = correct_a_only + correct_b_only
    if n_discordant == 0:
        return {"a_only": 0, "b_only": 0, "n": 0, "p_value": 1.0}
    result = binomtest(correct_a_only, n_discordant, 0.5)
    return {
        "a_only": correct_a_only,
        "b_only": correct_b_only,
        "n": n_discordant,
        "p_value": result.pvalue,
    }


# ---------------------------------------------------------------------------
# Percentile bootstrap CIs (B = 10,000, resampling samples).
# ---------------------------------------------------------------------------

def bootstrap_ci(
    statistic_fn,
    samples: list,
    b: int = B_BOOTSTRAP,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(samples)
    stats = np.empty(b)
    for i in range(b):
        idx = rng.integers(0, n, size=n)
        stats[i] = statistic_fn([samples[j] for j in idx])
    lower = np.percentile(stats, 100 * (alpha / 2))
    upper = np.percentile(stats, 100 * (1 - alpha / 2))
    return (float(lower), float(upper))


def bootstrap_cdi(
    l1_outcomes: list[bool],
    l3_outcomes: list[bool],
    b: int = B_BOOTSTRAP,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float] | None:
    """Two-stratum percentile bootstrap for CDI = SVR(L3)/SVR(L1).

    CDI's numerator and denominator come from DIFFERENT samples (each level
    has its own n = 60), so resampling must be stratified: within L1 and
    within L3 independently per replicate, recomputing both SVRs and forming
    the ratio. Returns None if the point estimate is undefined
    (SVR(L1) = 0, no imputation).
    """
    point = cdi_ratio(svr(confusion_counts([True] * len(l1_outcomes), l1_outcomes)),
                      svr(confusion_counts([True] * len(l3_outcomes), l3_outcomes)))
    if point is None:
        return None
    rng = np.random.default_rng(seed)
    n1, n3 = len(l1_outcomes), len(l3_outcomes)
    stats = np.empty(b)
    for i in range(b):
        idx1 = rng.integers(0, n1, size=n1)
        idx3 = rng.integers(0, n3, size=n3)
        svr1 = svr(confusion_counts([True] * n1, [l1_outcomes[j] for j in idx1]))
        svr3 = svr(confusion_counts([True] * n3, [l3_outcomes[j] for j in idx3]))
        stats[i] = svr3 / svr1 if svr1 > 0 else np.nan
    valid = stats[~np.isnan(stats)]
    if len(valid) == 0:
        return (float("nan"), float("nan"))
    lower = np.percentile(valid, 100 * (alpha / 2))
    upper = np.percentile(valid, 100 * (1 - alpha / 2))
    return (float(lower), float(upper))


# ---------------------------------------------------------------------------
# Holm-Bonferroni across the pre-registered family.
# ---------------------------------------------------------------------------

def holm_bonferroni(p_values: dict[str, float], alpha: float = 0.05) -> dict[str, bool]:
    """Returns {test_name: rejected_null}. The family is fixed in advance:
    the 6 McNemar tests (2 comparisons x 3 levels)."""
    ordered = sorted(p_values.items(), key=lambda kv: kv[1])
    m = len(ordered)
    rejected: dict[str, bool] = {}
    running_max = 0.0
    for i, (name, p) in enumerate(ordered):
        adjusted = min(1.0, (m - i) * p)
        running_max = max(running_max, adjusted)
        rejected[name] = running_max <= alpha
    return rejected


def holm_adjusted(p_values: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values, monotone in the ordered p-values.
    holm_bonferroni(p, alpha)[k] is equivalent to holm_adjusted(p)[k] <= alpha;
    this form is what a results table reports."""
    ordered = sorted(p_values.items(), key=lambda kv: kv[1])
    m = len(ordered)
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for i, (name, p) in enumerate(ordered):
        running_max = max(running_max, min(1.0, (m - i) * p))
        adjusted[name] = running_max
    return adjusted


def bootstrap_stratified(
    strata: list[list],
    statistic_fn,
    b: int = B_BOOTSTRAP,
    alpha: float = 0.05,
    seed: int = 0,
) -> tuple[float, float]:
    """Percentile bootstrap resampling each stratum independently.

    Each constraint level is its own sample, so any statistic spanning
    levels (CDI under the difference or slope definitions) is resampled
    within level, as bootstrap_cdi does for the ratio. statistic_fn
    receives the list of resampled strata; NaN replicates are dropped.
    """
    rng = np.random.default_rng(seed)
    stats = np.empty(b)
    for i in range(b):
        resampled = [
            [stratum[j] for j in rng.integers(0, len(stratum), size=len(stratum))]
            for stratum in strata
        ]
        stats[i] = statistic_fn(resampled)
    valid = stats[~np.isnan(stats)]
    if len(valid) == 0:
        return (float("nan"), float("nan"))
    return (
        float(np.percentile(valid, 100 * (alpha / 2))),
        float(np.percentile(valid, 100 * (1 - alpha / 2))),
    )


# ---------------------------------------------------------------------------
# Fleiss' kappa across the 3 votes per item (judge agreement).
# ---------------------------------------------------------------------------

def fleiss_kappa(votes: list[list[int]], categories: int = 2) -> float:
    """votes[i] = list of category indices from the 3 votes for item i."""
    n_items = len(votes)
    if n_items == 0:
        return float("nan")
    n_raters = len(votes[0])
    if n_raters <= 1:
        return float("nan")
    counts = np.zeros((n_items, categories))
    for i, row in enumerate(votes):
        for v in row:
            counts[i, v] += 1
    p_j = counts.sum(axis=0) / (n_items * n_raters)
    p_i = (np.sum(counts**2, axis=1) - n_raters) / (n_raters * (n_raters - 1))
    p_bar = p_i.mean()
    p_e = np.sum(p_j**2)
    if p_e == 1:
        # all votes fall in one category: kappa is undefined (0/0), not
        # perfect agreement — return NaN and let the caller log the note
        return float("nan")
    return float((p_bar - p_e) / (1 - p_e))