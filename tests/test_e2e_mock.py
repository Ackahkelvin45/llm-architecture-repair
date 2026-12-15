"""End-to-end mock test: generation -> extraction -> all three guardrails.

Runs the full pipeline against the mock client: generates a small cell,
validates intake, extracts graphs, labels ground truth, and runs the
Symbolic, Neural (both configs) and Hybrid guardrails over the samples.
Verifies the JSONL log contains the pre-registered record kinds.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from benchmark.generation import GenerationRunner, IntakeValidator
from evaluation.differential import run_differential_test
from evaluation.run_logger import RunLogger
from neural.guardrail import NeuralGuardrail
from neural.hybrid import HybridGuardrail
from neural.llm_client import MockClient
from rules.spec import RuleSet

PASS, FAIL = "PASS", "FAIL"
failures: list[str] = []


def report(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{PASS if ok else FAIL}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


# A mock generator that emits a conforming Clean Architecture sample with a
# violation (presentation imports infrastructure directly).
VIOLATING_PROGRAM = """```python
# presentation_api.py
import infrastructure_store

class PresentationAPI:
    def handle(self, request):
        return infrastructure_store.save(request)
```

```python
# infrastructure_store.py
class DatabaseStore:
    def save(self, item):
        return True
```

```python
# application_service.py
class OrderService:
    def place(self, order):
        return order
```
"""

# A conforming sample: presentation -> application -> infrastructure.
VALID_SOURCES_RESPONSE = """```python
# presentation_api.py
import application_service

class PresentationAPI:
    def __init__(self, service):
        self.service = service

    def handle(self, request):
        return self.service.place(request)
```

```python
# application_service.py
import infrastructure_store

class OrderService:
    def __init__(self, store):
        self.store = store

    def place(self, order):
        return self.store.save(order)
```

```python
# infrastructure_store.py
class DatabaseStore:
    def save(self, item):
        return True
```
"""


def mock_generator(system: str, prompt: str) -> str:
    # alternate violating / valid responses deterministically
    mock_generator.counter += 1
    if mock_generator.force_bad:
        return BAD_PROGRAM
    return VIOLATING_PROGRAM if mock_generator.counter % 2 else VALID_SOURCES_RESPONSE


mock_generator.counter = 0
mock_generator.force_bad = False

# A non-conforming response: missing role prefix and no Service class
BAD_PROGRAM = """```python
# api.py
class API:
    pass
```
"""


def mock_judge(system: str, prompt: str) -> str:
    # truth-aware mock: the presentation module itself importing
    # infrastructure is the violation; the application module importing it
    # is legal (dependency inversion)
    import re as _re
    for block in _re.findall(r"```python\n(.*?)```", prompt, _re.DOTALL):
        first = block.strip().splitlines()[0] if block.strip() else ""
        if "presentation" in first and "import infrastructure_store" in block:
            return "VIOLATION\npresentation imports infrastructure directly."
    return "VALID\nno forbidden edges present."


def mock_hybrid(system: str, prompt: str) -> str:
    return "QUALIFIES\nperforms data transformation."


def test_end_to_end() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        logger = RunLogger("mock-e2e", results_dir=tmp_path / "results" / "raw")

        gen_client = MockClient("claude-sonnet-5", mock_generator)
        judge_client = MockClient("claude-haiku-4-5", mock_judge)
        hybrid_client = MockClient("claude-haiku-4-5", mock_hybrid)

        runner = GenerationRunner(gen_client := gen_client, logger=logger, artifacts_dir=tmp_path)
        samples = runner.generate_cell(
            generator="claude",
            pattern="clean_architecture",
            level=1,
            constraints_stated=True,
            n_samples=4,
            start_index=0,
        )
        report("generation produced 4 conforming samples", len(samples) == 4,
               f"got {len(samples)}, exclusions={runner.exclusions}")

        # ground truth + differential over the generated samples
        diff_samples = [
            {"sample_id": s.sample_id, "pattern": s.pattern, "sources": s.sources}
            for s in samples
        ]
        diff = run_differential_test(diff_samples, logger=logger)
        report("differential agreement over generated samples",
               diff.n_disagreements == 0,
               f"{diff.n_disagreements} disagreements")

        # neural guardrail, both configs
        neural_raw = NeuralGuardrail("N-Raw", judge_client, logger)
        rule_set = RuleSet.for_pattern("clean_architecture")
        from extractor.ast_extractor import ASTDependencyExtractor
        verdicts = []
        for s in samples:
            graph = ASTDependencyExtractor(s.pattern).extract(s.sources)
            v = neural_raw.judge(s.sample_id, s.pattern, s.level, code="\n".join(s.sources.values()))
            verdicts.append(v)
        report("neural N-Raw produced 3 votes per sample",
               all(len(v.votes) == 3 for v in verdicts))

        graph_client = MockClient("claude-haiku-4-5", mock_judge)
        neural_graph = NeuralGuardrail("N-Graph", graph_client, logger)
        v0 = neural_graph.judge(
            samples[0].sample_id, samples[0].pattern, samples[0].level,
            graph=ASTDependencyExtractor(samples[0].pattern).extract(samples[0].sources),
        )
        report("neural N-Graph produced a verdict", v0.valid is not None,
               f"votes={v0.votes}")

        # hybrid guardrail
        hybrid_client = MockClient("claude-haiku-4-5", mock_hybrid)
        hybrid = HybridGuardrail(RuleSet.for_pattern("clean_architecture"), hybrid_client, logger)
        hv = hybrid.check(samples[0].sample_id,
                          ASTDependencyExtractor(samples[0].pattern).extract(samples[0].sources),
                          samples[0].sources, level=1)
        report("hybrid produced a verdict", hv.valid is not None,
               f"stage1={hv.stage1_valid} stage2={hv.stage2_checked}")

        # log schema: all pre-registered kinds present. differential_event appears
        # only when the two implementations disagree — the generated samples
        # agree, so assert the two kinds that must always be present and
        # verify differential_event logging separately (see
        # test_differential.py, which exercises disagreement logging).
        log_path = logger.path
        kinds = set()
        for line in log_path.read_text().splitlines():
            kinds.add(json.loads(line).get("kind"))
        report("JSONL log contains pre-registered record kinds",
               "api_call" in kinds and "guardrail_call" in kinds,
               f"kinds={kinds}")

        # frozen artefacts
        out = runner.persist(samples)
        report("benchmark artefacts frozen (manifest + samples)",
               (out / "manifest.json").exists() and len(list(out.iterdir())) > 4)

        # JSONL schema details: hybrid api_calls have non-null parsed verdicts;
        # guardrail calls carry real CBO thresholds
        parsed_null = True
        cbo_values = set()
        for line in log_path.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("kind") == "api_call" and rec.get("judge_config") == "Hybrid":
                if rec.get("parsed_verdict") is None:
                    parsed_null = False
            if rec.get("kind") == "guardrail_call" and rec.get("guardrail", "").startswith("Neural"):
                cbo_values.add(rec.get("cbo_threshold"))
        report("hybrid api_calls have non-null parsed_verdict", parsed_null)
        report("neural guardrail_calls log real CBO thresholds",
               cbo_values and all(v in (9, 14) for v in cbo_values), f"cbo={cbo_values}")


def test_verdict_correctness() -> None:
    """Assert verdict CORRECTNESS, not just non-None (review finding)."""
    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-verdicts", results_dir=Path(tmp) / "r")
        judge_client = MockClient("claude-haiku-4-5", mock_judge)
        neural = NeuralGuardrail("N-Raw", judge_client, logger)
        v_bad = neural.judge("bad", "clean_architecture", 1, code=VIOLATING_PROGRAM)
        report("N-Raw marks the violating sample invalid", v_bad.valid is False,
               f"valid={v_bad.valid} votes={v_bad.votes}")
        v_good = neural.judge("good", "clean_architecture", 1, code=VALID_SOURCES_RESPONSE)
        report("N-Raw marks the valid sample valid", v_good.valid is True,
               f"valid={v_good.valid} votes={v_good.votes}")


def test_exclusion_and_retry() -> None:
    """Exclusion path: bad on first attempt, conforming on second."""
    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-exclusion", results_dir=Path(tmp) / "r")
        calls = {"n": 0}

        def flaky(system: str, prompt: str) -> str:
            calls["n"] += 1
            return BAD_PROGRAM if calls["n"] == 1 else VALID_SOURCES_RESPONSE

        runner = GenerationRunner(MockClient("claude-sonnet-5", flaky),
                                  logger=logger, artifacts_dir=Path(tmp))
        samples = runner.generate_cell(
            generator="claude", pattern="clean_architecture", level=1,
            constraints_stated=True, n_samples=1, start_index=0,
        )
        report("exclusion path: 1 sample accepted after 1 regeneration",
               len(samples) == 1 and len(runner.attempt_log) == 2,
               f"samples={len(samples)} attempts={len(runner.attempt_log)}")
        report("attempt log records regenerated outcome",
               any(a["outcome"] == "regenerated" for a in runner.attempt_log),
               f"attempts={runner.attempt_log}")

    # retry exhaustion: all-bad responder
    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-exhaust", results_dir=Path(tmp) / "r")
        mock_generator.force_bad = True
        try:
            runner = GenerationRunner(MockClient("claude-sonnet-5", mock_generator),
                                      logger=logger, artifacts_dir=Path(tmp))
            samples = runner.generate_cell(
                generator="claude", pattern="clean_architecture", level=1,
                constraints_stated=True, n_samples=2, start_index=0,
            )
        finally:
            mock_generator.force_bad = False
        report("retry exhaustion: 0 accepted, 6 attempts, summary written",
               len(samples) == 0
               and runner.cell_summaries[0]["attempts"] == 6
               and runner.cell_summaries[0]["accepted"] == 0
               and runner.cell_summaries[0]["attempts_per_accepted"] is None,
               f"summary={runner.cell_summaries}")


def test_hybrid_unparseable_and_no_service() -> None:
    from extractor.ast_extractor import ASTDependencyExtractor
    from rules.spec import RuleSet

    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-hybrid", results_dir=Path(tmp) / "r")
        garbage = MockClient("claude-haiku-4-5", lambda s, p: "I cannot assess this.")
        # rebuild sources dict from the fenced blocks
        import re
        blocks = re.findall(r"```python\n(.*?)```", VALID_SOURCES_RESPONSE, re.DOTALL)
        srcs = {}
        for b in blocks:
            first = b.strip().splitlines()[0]
            name = re.match(r"#\s*([\w/.\-]+\.py)", first).group(1)
            srcs[name] = "\n".join(b.strip().splitlines()[1:])
        hybrid = HybridGuardrail(RuleSet.for_pattern("clean_architecture"), garbage, logger)
        graph = ASTDependencyExtractor("clean_architecture").extract(srcs)
        hv = hybrid.check("s1", graph, srcs, level=1)
        report("hybrid stage 2 all-unparseable -> valid None",
               hv.valid is None and hv.stage2_votes == [None, None, None],
               f"valid={hv.valid} votes={hv.stage2_votes}")


def test_persist_round_trip() -> None:
    """persist writes original paths; load_samples reads back identical sources."""
    from benchmark.generation import load_samples
    from extractor.ast_extractor import ASTDependencyExtractor

    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-persist", results_dir=Path(tmp) / "r")
        runner = GenerationRunner(MockClient("claude-sonnet-5", mock_generator),
                                  logger=logger, artifacts_dir=Path(tmp))
        samples = runner.generate_cell(
            generator="claude", pattern="clean_architecture", level=1,
            constraints_stated=True, n_samples=2, start_index=0,
        )
        # give one sample a package path to verify round-trip
        samples[0].sources["app/presentation_api.py"] = samples[0].sources.pop(
            [k for k in samples[0].sources if k.startswith("presentation_api")][0]
        )
        out = runner.persist(samples)
        loaded = load_samples(out)
        ok = len(loaded) == len(samples)
        for orig, back in zip(samples, loaded):
            if set(orig.sources) != set(back.sources):
                ok = False
                break
            for k in orig.sources:
                if orig.sources[k] != back.sources[k]:
                    ok = False
                    break
            g1 = ASTDependencyExtractor(orig.pattern).extract(orig.sources)
            g2 = ASTDependencyExtractor(back.pattern).extract(back.sources)
            if g1.edges != g2.edges or g1.modules.keys() != g2.modules.keys():
                ok = False
                break
        report("persist round-trip: sources and graphs identical", ok)


def test_robustness_runner() -> None:
    from benchmark.robustness import RobustnessRunner, select_stratified_subset

    # balanced subset selection + underfill raises
    pool = []
    idx = 0
    for level in (1, 2, 3):
        for generator in ("claude", "deepseek"):
            for stated in (True, False):
                for _ in range(5):
                    pool.append({
                        "sample_id": f"s{idx}", "pattern": "clean_architecture",
                        "level": level, "generator": generator,
                        "constraints_stated": stated,
                    })
                    idx += 1
    subset = select_stratified_subset(pool, "clean_architecture", per_cell=20)
    report("robustness subset: 60 samples", len(subset) == 60, f"got {len(subset)}")
    try:
        select_stratified_subset(pool[:30], "clean_architecture", per_cell=20)
        report("robustness subset: underfill raises ValueError", False)
    except ValueError:
        report("robustness subset: underfill raises ValueError", True)

    # runner over the mock + interaction computed
    with tempfile.TemporaryDirectory() as tmp:
        logger = RunLogger("mock-robust", results_dir=Path(tmp) / "r")
        runner = RobustnessRunner(
            MockClient("claude-haiku-4-5", mock_judge),
            MockClient("gpt-5.6-luna", mock_judge),
            logger,
        )
        code_of = {
            s["sample_id"]: VIOLATING_PROGRAM if int(s["sample_id"][1:]) % 2 else VALID_SOURCES_RESPONSE
            for s in subset
        }
        truth = {
            s["sample_id"]: int(s["sample_id"][1:]) % 2 != 0  # odd -> violating
            for s in subset
        }
        # N-Graph needs a graph per sample; build one from each sample's code
        from benchmark.generation import GenerationRunner
        from extractor.ast_extractor import ASTDependencyExtractor
        graph_of = {
            sid: ASTDependencyExtractor("clean_architecture").extract(
                GenerationRunner._parse_files(code)
            )
            for sid, code in code_of.items()
        }
        records = runner.run(subset, code_of, graph_of=graph_of)
        report("robustness runner: 240 records (60 samples x 2 judges x 2 configs)",
               len(records) == 240, f"got {len(records)}")
        configs = {r.config for r in records}
        report("robustness configs distinct",
               configs == {"N-Raw/primary", "N-Raw/robustness",
                           "N-Graph/primary", "N-Graph/robustness"},
               f"configs={configs}")
        # N-Graph is required: omitting graph_of must raise, not silently skip
        try:
            runner.run(subset[:1], code_of)
            report("robustness: missing graph_of raises", False)
        except ValueError:
            report("robustness: missing graph_of raises", True)
        analysis = RobustnessRunner.analyse_2x2(records, truth)
        report("robustness 2x2 computes interaction",
               analysis["interaction"] is not None,
               f"analysis={analysis}")
        per_config = RobustnessRunner.analyse_2x2(records, truth, config="N-Raw")
        report("robustness 2x2 scopes to one config",
               per_config["n_records"] == 120 and per_config["config"] == "N-Raw",
               f"per_config={per_config}")


if __name__ == "__main__":
    test_end_to_end()
    test_verdict_correctness()
    test_exclusion_and_retry()
    test_hybrid_unparseable_and_no_service()
    test_persist_round_trip()
    test_robustness_runner()
    print()
    if failures:
        print(f"{len(failures)} FAILED: {failures}")
        raise SystemExit(1)
    print("End-to-end mock test passed.")