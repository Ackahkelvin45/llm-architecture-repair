"""Neural Guardrail: LLM-as-judge under two input configurations.

- N-Raw: the judge sees the raw code.
- N-Graph: the judge sees the AST-derived dependency graph.

Three judgments per sample with temperature 1.0; majority aggregation
happens strictly downstream (per-vote records are logged, so per-vote
FPR/FNR and Fleiss' kappa are computable by construction).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from extractor.ast_extractor import DependencyGraph
from evaluation.run_logger import RunLogger
from neural.llm_client import BatchRunner, LLMClient, parse_verdict
from neural.prompts import JUDGE_SYSTEM, judge_prompt_graph, judge_prompt_raw
from rules.spec import CBO_THRESHOLDS


@dataclass
class NeuralVerdict:
    """Majority verdict plus the per-vote record for downstream analysis."""

    valid: bool | None  # None if no majority among parseable votes
    votes: list[bool | None] = field(default_factory=list)
    split_direction: dict[str, int] = field(default_factory=dict)  # vote counts


def graph_summary(graph: DependencyGraph) -> str:
    """Serialise the dependency graph for the N-Graph configuration."""
    lines = ["modules:"]
    for name, node in graph.modules.items():
        props = ",".join(sorted(node.properties)) or "none"
        lines.append(f"  {name} (role={node.role}, properties={props})")
    lines.append("imports:")
    for (src, tgt), count in sorted(graph.edges.items()):
        lines.append(f"  {src} -> {tgt} ({count})")
    lines.append("class couplings (CBO):")
    for cls, cbo in sorted(graph.cbo.items()):
        lines.append(f"  {cls}: {cbo}")
    return "\n".join(lines)


class NeuralGuardrail:
    """Three-vote judge under one input configuration."""

    VOTES = 3

    def __init__(
        self,
        config: str,
        client: LLMClient,
        logger: RunLogger,
        max_tokens: int = 1024,
        guardrail_label: str | None = None,
    ) -> None:
        """``max_tokens`` is the per-vote output cap.

        A reasoning judge spends part of that budget thinking before it
        answers, so a cap sized for a one-line verdict can return an empty
        response and an unparseable vote. The robustness judge is therefore
        given more headroom than the primary judge.
        """
        assert config in ("N-Raw", "N-Graph")
        self.config = config
        self.logger = logger
        self.max_tokens = max_tokens
        # The robustness stage judges the SAME samples, levels and thresholds
        # with the same primary client. Without a distinct label its rows are
        # indistinguishable from the main evaluation's, and a resumed run
        # would reuse one stage's verdict for the other.
        self.guardrail_label = guardrail_label or f"Neural-{config}"
        self.runner = BatchRunner(client, logger, batch_id=f"neural-{config}")

    def judge(
        self,
        sample_id: str,
        pattern: str,
        level: int,
        code: str | None = None,
        graph: DependencyGraph | None = None,
        cbo_threshold: int = CBO_THRESHOLDS[0],
    ) -> NeuralVerdict:
        """Run 3 votes and aggregate by majority. ``code`` for N-Raw,
        ``graph`` for N-Graph. Level 3 runs happen once per CBO threshold
        (N=9 and N=14); the threshold is stated in the prompt and logged."""
        jobs = []
        for vote_index in range(self.VOTES):
            if self.config == "N-Raw":
                prompt = judge_prompt_raw(pattern, level, code or "", cbo_threshold)
            else:
                assert graph is not None
                prompt = judge_prompt_graph(pattern, level, graph_summary(graph), cbo_threshold)
            jobs.append(
                {
                    "sample_id": sample_id,
                    "rule_id": None,
                    "judge_config": self.config,
                    "vote_index": vote_index,
                    "system": JUDGE_SYSTEM,
                    "prompt": prompt,
                }
            )
        responses = self.runner.run(jobs, max_tokens=self.max_tokens)
        votes = [parse_verdict(r.raw_response) for r in responses]
        verdict = NeuralVerdict(valid=self._majority(votes), votes=votes, split_direction=self._split(votes))
        self.logger.log_guardrail_call(
            sample_id=sample_id,
            guardrail=self.guardrail_label,
            level=level,
            cbo_threshold=cbo_threshold,
            verdict={"valid": verdict.valid, "votes": votes, "split": verdict.split_direction},
            execution_time_ms=0.0,
        )
        return verdict

    @staticmethod
    def _majority(votes: list[bool | None]) -> bool | None:
        """Majority over parseable votes.

        A majority requires at least 2 parseable votes and STRICTLY more
        than half of them on one side. So 2-1 resolves to the side with
        two votes (section 3.6 keeps 2-1 splits and records their
        direction), 3-0 resolves unanimously, and an even split — 1-1 when
        one vote is unparseable — returns None rather than False, because
        an unparseable vote must never be scored as a violation."""
        valid_votes = [v for v in votes if v is not None]
        if len(valid_votes) < 2:
            return None  # no majority possible
        trues = sum(valid_votes)
        if trues * 2 > len(valid_votes):
            return True
        if trues * 2 < len(valid_votes):
            return False
        return None  # exact tie among parseable votes: no majority

    @staticmethod
    def _split(votes: list[bool | None]) -> dict[str, int]:
        """Vote counts by category. The 2-1 split-direction labels are
        derivable downstream from these counts (valid=2 & violation=1 etc.),
        so the log records the raw composition rather than derived labels."""
        return {
            "valid": sum(1 for v in votes if v is True),
            "violation": sum(1 for v in votes if v is False),
            "unparseable": sum(1 for v in votes if v is None),
        }