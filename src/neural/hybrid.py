"""Hybrid Guardrail: symbolic structural stage, then neural semantic stage.

Stage 1 (symbolic): the Z3 per-sample oracle checks the structural rules.
Stage 2 (neural): only when stage 1 passes, a semantic check runs on
Service classes via the three-criterion rubric (data transformation,
conditional validation logic, or orchestrating calls across multiple
repositories). A sample that passes stage 1 but fails stage 2 is invalid.

Stage-2 composition rule (per the proposal): a sample's per-vote result
qualifies only if ALL its Service classes qualify. Per-vote results
aggregate by majority over parseable votes; fewer than two parseable votes
yield None, never a coerced verdict.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field

from extractor.ast_extractor import DependencyGraph
from evaluation.run_logger import RunLogger
from neural.llm_client import BatchRunner, LLMClient, parse_qualification
from neural.prompts import HYBRID_RUBRIC, hybrid_stage2_prompt
from rules.spec import RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail


@dataclass
class HybridVerdict:
    valid: bool | None
    stage1_valid: bool
    stage2_checked: bool = False
    stage2_votes: list[bool | None] = field(default_factory=list)


class HybridGuardrail:
    """Two-stage pipeline: symbolic structural gate, neural semantic check."""

    VOTES = 3

    def __init__(
        self,
        rule_set: RuleSet,
        client: LLMClient,
        logger: RunLogger,
        stage2_max_tokens: int = 1024,
    ) -> None:
        """``stage2_max_tokens`` is the per-vote output cap for the semantic
        stage. A reasoning judge spends part of it thinking before it
        answers, so it needs more headroom than a one-line verdict."""
        self.stage2_max_tokens = stage2_max_tokens
        self.symbolic = SymbolicGuardrail(rule_set)
        self.runner = BatchRunner(client, logger, batch_id="hybrid-stage2")
        self.logger = logger

    def check(
        self,
        sample_id: str,
        graph: DependencyGraph,
        sources: dict[str, str],
        level: int,
        cbo_threshold: int | None = None,
    ) -> HybridVerdict:
        stage1 = self.symbolic.check(graph, level, cbo_threshold)
        verdict = self._check_inner(sample_id, graph, sources, level, cbo_threshold, stage1)
        self.logger.log_guardrail_call(
            sample_id=sample_id,
            guardrail="Hybrid",
            level=level,
            cbo_threshold=cbo_threshold or 0,
            verdict={"valid": verdict.valid, "stage1": stage1.valid, "stage2_votes": verdict.stage2_votes},
            execution_time_ms=0.0,
        )
        return verdict

    def _check_inner(
        self,
        sample_id: str,
        graph: DependencyGraph,
        sources: dict[str, str],
        level: int,
        cbo_threshold: int | None,
        stage1,
    ) -> HybridVerdict:
        if stage1.valid:
            # stage 2: semantic check on Service classes only
            service_code = self._extract_service_classes(sources)
            if not service_code:
                return HybridVerdict(valid=True, stage1_valid=True, stage2_checked=False)
            votes = self._judge_services(sample_id, service_code)
            qualified = [v for v in votes if v is not None]
            # Majority over parseable votes (per section 3.6): strictly more
            # than half of parseable votes agree, with at least 2 parseable.
            # A 2-1 split IS a majority — the earlier all-agree rule logged
            # such splits as undecided, contradicting the documented rule
            # (found in post-run analysis; the run's one split was re-scored
            # in the analysis, not here).
            if len(qualified) < 2:
                valid = None
            else:
                trues = sum(qualified)
                if trues > len(qualified) / 2:
                    valid = True
                elif trues < len(qualified) / 2:
                    valid = False
                else:
                    valid = None  # exact tie among parseable votes
            return HybridVerdict(
                valid=valid,
                stage1_valid=True,
                stage2_checked=True,
                stage2_votes=votes,
            )
        return HybridVerdict(valid=False, stage1_valid=False)

    def _extract_service_classes(self, sources: dict[str, str]) -> list[str]:
        """Collect Service-class source blocks for the semantic stage."""
        blocks: list[str] = []
        for path, source in sources.items():
            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and "service" in node.name.lower():
                    blocks.append(ast.get_source_segment(source, node) or "")
        return [b for b in blocks if b.strip()]

    def _judge_services(self, sample_id: str, service_blocks: list[str]) -> list[bool | None]:
        votes: list[bool | None] = []
        for vote_index in range(self.VOTES):
            verdicts = []
            for block in service_blocks:
                job = {
                    "sample_id": sample_id,
                    "rule_id": "hybrid-stage2",
                    "judge_config": "Hybrid",
                    "vote_index": vote_index,
                    "system": HYBRID_RUBRIC,
                    "prompt": hybrid_stage2_prompt(block),
                    "parser": parse_qualification,
                }
                responses = self.runner.run([job], max_tokens=self.stage2_max_tokens)
                verdicts.append(parse_qualification(responses[0].raw_response))
            # Stage-2 composition rule (per the proposal): a sample's vote
            # qualifies only if ALL its Service classes qualify. Any False
            # -> False; all True -> True; otherwise (any None, no False)
            # -> None. Do not coerce [True, None] to True.
            if any(v is False for v in verdicts):
                votes.append(False)
            elif verdicts and all(v is True for v in verdicts):
                votes.append(True)
            else:
                votes.append(None)
        return votes