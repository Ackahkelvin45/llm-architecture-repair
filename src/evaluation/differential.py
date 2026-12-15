"""Differential testing harness: labeller vs Symbolic Guardrail.

Every disagreement between the two independent rule implementations means
a bug in one of them. This harness runs both over a corpus, reports
agreement, and logs each disagreement as a first-class diagnostic event.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from extractor.ast_extractor import ASTDependencyExtractor
from labeller.ground_truth import GroundTruthLabeller
from rules.spec import CBO_THRESHOLDS, RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail


@dataclass
class DifferentialReport:
    n_samples: int
    n_comparisons: int
    n_agreements: int
    n_disagreements: int
    disagreements: list[dict]

    @property
    def agreement_rate(self) -> float:
        return self.n_agreements / self.n_comparisons if self.n_comparisons else float("nan")


def _canonical_rule_name(rule_id: str) -> str:
    """Map both implementations' rule names to a canonical form.

    The labeller names rules ``{pattern}-L1-{s}->{t}``; the Z3 encoding names
    them ``rule_L1_{s}_not_{t}``. Both denote the same rule; the canonical
    form is ``L1:{s}->{t}`` (and likewise for conditional rule IDs, which
    already match). The labeller's synthetic GLOBAL rule maps to the
    conjunction, which the Z3 side expresses as the joint check — it is
    dropped from identity comparison since it adds no discriminating rule.
    """
    if rule_id.endswith("-L3-GLOBAL"):
        return ""
    if "-L1-" in rule_id:
        pair = rule_id.split("-L1-")[1]
        return f"L1:{pair}"
    # Z3-side names first (they also contain "-L2-")
    if rule_id.startswith("rule_L1_"):
        s, t = rule_id[len("rule_L1_"):].split("_not_")
        return f"L1:{s}->{t}"
    if rule_id.startswith("rule_") and "-L2-" in rule_id:
        # rule_CA-L2-1_<module> -> CA-L2-1 (module suffix is per-instance);
        # the module name may contain underscores, so extract the rule ID
        # by pattern
        match = re.match(r"((?:CA|MVC|HX)-L2-\d+)", rule_id[len("rule_"):])
        return match.group(1) if match else rule_id
    if "-L2-" in rule_id:
        # labeller uses the bare rule ID (CA-L2-1); keep it whole
        return rule_id
    # Level 3 CBO: labeller emits {pattern}-L3-CBO<N>; Z3 emits
    # rule_L3_CBO<N>_<ClassName> (class names may contain underscores, so
    # match the threshold digits and ignore the rest). Both -> L3:CBO<N>.
    if "-L3-CBO" in rule_id:
        threshold = rule_id.rsplit("-L3-CBO", 1)[1]
        return f"L3:CBO{threshold}"
    match = re.match(r"^rule_L3_CBO(\d+)", rule_id)
    if match:
        return f"L3:CBO{match.group(1)}"
    return rule_id


def run_differential_test(
    samples: list[dict],
    logger=None,
) -> DifferentialReport:
    """Run both implementations over ``samples``.

    Each sample dict: {sample_id, pattern, sources: {filename: source}}.
    Both implementations are evaluated at every level x CBO threshold.
    """
    disagreements: list[dict] = []
    n_comparisons = 0

    for sample in samples:
        pattern = sample["pattern"]
        rule_set = RuleSet.for_pattern(pattern)
        graph = ASTDependencyExtractor(pattern).extract(sample["sources"])
        labeller = GroundTruthLabeller(rule_set)
        guardrail = SymbolicGuardrail(rule_set)

        for level in (1, 2, 3):
            # the CBO threshold is inert below Level 3; running both
            # thresholds there would double-count agreements and inflate
            # the agreement denominator
            thresholds = CBO_THRESHOLDS if level >= 3 else (CBO_THRESHOLDS[0],)
            for threshold in thresholds:
                label = labeller.label(graph, level, threshold)
                verdict = guardrail.check(graph, level, threshold)
                n_comparisons += 1
                # compare violation IDENTITY, not just the valid boolean:
                # two implementations can agree "invalid" for different
                # wrong reasons. Names are canonicalised across the two
                # implementations first, and compared as SETS: the labeller
                # emits one Violation per offending edge while Z3 emits one
                # tracked assertion per rule, so multiplicity differs by
                # construction and only the rule SET must match.
                labeller_rules = sorted(
                    {c for c in (_canonical_rule_name(v.rule_id) for v in label.violations) if c}
                )
                symbolic_rules = sorted(
                    {c for c in (_canonical_rule_name(r) for r in verdict.violated_rules) if c}
                )
                identity_match = labeller_rules == symbolic_rules
                if label.valid != verdict.valid or not identity_match:
                    event = {
                        "sample_id": sample["sample_id"],
                        "level": level,
                        "cbo_threshold": threshold,
                        "labeller_valid": label.valid,
                        "symbolic_valid": verdict.valid,
                        "labeller_violations": labeller_rules,
                        "unsat_core": verdict.unsat_core,
                        "identity_match": identity_match,
                    }
                    disagreements.append(event)
                    if logger is not None:
                        logger.log_differential_event(
                            sample_id=sample["sample_id"],
                            level=level,
                            labeller_valid=label.valid,
                            symbolic_valid=verdict.valid,
                            labeller_violations=labeller_rules,
                            unsat_core=verdict.unsat_core,
                        )

    return DifferentialReport(
        n_samples=len(samples),
        n_comparisons=n_comparisons,
        n_agreements=n_comparisons - len(disagreements),
        n_disagreements=len(disagreements),
        disagreements=disagreements,
    )