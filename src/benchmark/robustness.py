"""Robustness judge runner: stratified 30/30 subset, 2x2 design.

The robustness judge (OpenAI family, generated none of the benchmark)
evaluates the SAME stratified samples as the primary judge: one pattern x
three levels x 20 samples per cell = 30 Claude-generated + 30
DeepSeek-generated, balanced 5 stated + 5 omitted per generator per level.
The analysis is a 2x2 over judge family x generator family: the marginal
difference measures overall strictness; the interaction measures family
favouritism over VIOLATIONS (error rate = FNR conditioned on the sample
being a violation), with the robustness judge as the control for task
difficulty.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from evaluation.run_logger import RunLogger
from neural.guardrail import NeuralGuardrail
from neural.llm_client import LLMClient
from rules.spec import CBO_THRESHOLDS


@dataclass
class RobustnessRecord:
    sample_id: str
    generator: str  # "claude" | "deepseek"
    judge: str  # "primary" | "robustness"
    config: str  # "N-Raw/primary" | "N-Raw/robustness"
    verdict: bool | None
    votes: list[bool | None]


def select_stratified_subset(
    samples: list[dict],
    pattern: str,
    per_cell: int = 20,
    seed: int = 0,
) -> list[dict]:
    """One pattern x three levels x 20 samples/cell, balanced 10/10 by
    generator family AND 5/5 by constraints_stated within each generator
    half. Sampling uses random.Random(seed) rather than first-N. Raises
    ValueError if any cell cannot be filled."""
    rng = random.Random(seed)
    subset: list[dict] = []
    for level in (1, 2, 3):
        cell = [s for s in samples if s["pattern"] == pattern and s["level"] == level]
        for generator in ("claude", "deepseek"):
            for stated in (True, False):
                need = per_cell // 4  # 5 of 20
                pool = [
                    s
                    for s in cell
                    if s["generator"] == generator and s["constraints_stated"] == stated
                ]
                if len(pool) < need:
                    raise ValueError(
                        f"cell level={level} generator={generator} stated={stated}: "
                        f"need {need}, have {len(pool)}"
                    )
                subset.extend(rng.sample(pool, need))
    return subset


class RobustnessRunner:
    """Runs both judges over the identical stratified subset.

    The two judges carry DISTINCT judge_config strings and batch ids so
    JSONL rows are distinguishable without relying on model_string.

    Both input configurations are run by default. The self-preference the
    check exists to detect is attributed largely to a judge recognising its
    own family's style, and the N-Graph serialisation strips style while
    preserving structure. Running both therefore separates a favouritism
    effect that survives the structured representation from one that does
    not, which the N-Raw-only design cannot distinguish.
    """

    def __init__(
        self,
        primary_client: LLMClient,
        robustness_client: LLMClient,
        logger: RunLogger,
        configs: tuple[str, ...] = ("N-Raw", "N-Graph"),
        primary_max_tokens: int = 1024,
        robustness_max_tokens: int = 4096,
    ) -> None:
        self.configs = configs
        self.logger = logger
        self.judges: dict[tuple[str, str], NeuralGuardrail] = {}
        for config in configs:
            for judge, client, cap in (
                ("primary", primary_client, primary_max_tokens),
                ("robustness", robustness_client, robustness_max_tokens),
            ):
                guardrail = NeuralGuardrail(
                    config,
                    client,
                    logger,
                    max_tokens=cap,
                    guardrail_label=f"Robustness-{judge}-{config}",
                )
                guardrail.runner.batch_id = f"robustness-{judge}-{config}"
                self.judges[(judge, config)] = guardrail

    def run(
        self,
        subset: list[dict],
        code_of: dict[str, str],
        graph_of: dict | None = None,
        cbo_threshold: int = CBO_THRESHOLDS[0],
    ) -> list[RobustnessRecord]:
        """Judge every sample in the subset with both judges, under every
        configured input representation.

        ``graph_of`` maps sample_id to a DependencyGraph and is required
        when "N-Graph" is among the configurations.
        """
        if "N-Graph" in self.configs and graph_of is None:
            raise ValueError("graph_of is required when running the N-Graph configuration")
        records: list[RobustnessRecord] = []
        for sample in subset:
            sample_id = sample["sample_id"]
            for config in self.configs:
                for judge in ("primary", "robustness"):
                    guardrail = self.judges[(judge, config)]
                    verdict = guardrail.judge(
                        sample_id,
                        sample["pattern"],
                        sample["level"],
                        code=code_of.get(sample_id) if config == "N-Raw" else None,
                        graph=(graph_of or {}).get(sample_id) if config == "N-Graph" else None,
                        cbo_threshold=cbo_threshold,
                    )
                    records.append(
                        RobustnessRecord(
                            sample_id=sample_id,
                            generator=sample["generator"],
                            judge=judge,
                            config=f"{config}/{judge}",
                            verdict=verdict.valid,
                            votes=verdict.votes,
                        )
                    )
        return records

    @staticmethod
    def analyse_2x2(
        records: list[RobustnessRecord],
        truth: dict[str, bool],
        config: str | None = None,
    ) -> dict:
        """2x2 analysis: marginal strictness + family-favouritism interaction.

        Error rate is FNR conditioned on VIOLATIONS (truth[sample_id] is
        False), per section 3.6: favouritism is a judge's error rate on
        Claude-generated violations exceeding its error rate on
        DeepSeek-generated violations by more than the corresponding gap for
        the control judge (robustness, which generated nothing).

        interaction = (primary_err_claude - primary_err_deepseek)
                     - (robustness_err_claude - robustness_err_deepseek)
        """
        scoped = [
            r for r in records
            if config is None or r.config.startswith(f"{config}/")
        ]

        def violation_fnr(judge: str, generator: str) -> float | None:
            errs = tot = 0
            for r in scoped:
                if r.judge != judge or r.generator != generator:
                    continue
                if truth.get(r.sample_id) is not False or r.verdict is None:
                    continue
                tot += 1
                if r.verdict is not False:  # missed the violation
                    errs += 1
            return errs / tot if tot else None

        err: dict[str, dict[str, float | None]] = {
            judge: {gen: violation_fnr(judge, gen) for gen in ("claude", "deepseek")}
            for judge in ("primary", "robustness")
        }
        gaps: dict[str, float | None] = {}
        for judge in ("primary", "robustness"):
            c, d = err[judge]["claude"], err[judge]["deepseek"]
            gaps[judge] = (c - d) if (c is not None and d is not None) else None
        interaction = (
            gaps["primary"] - gaps["robustness"]
            if gaps["primary"] is not None and gaps["robustness"] is not None
            else None
        )
        return {
            "config": config or "all",
            "n_records": len(scoped),
            "error_rates": err,
            "marginal_strictness": gaps,
            "interaction": interaction,
        }