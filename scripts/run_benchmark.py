"""Benchmark orchestrator: generation, guardrails, robustness, reporting.

Runs the experiment end to end against live clients, or estimates what it
would cost without spending anything.

    # see the call and cost estimate first — no network, no spend
    python3 scripts/run_benchmark.py --dry-run

    # a small pilot to confirm the live path before committing the budget
    python3 scripts/run_benchmark.py --pilot

    # the full run
    python3 scripts/run_benchmark.py --ceiling 8.0

Design points that matter for the thesis:

- Generation and judging are separate stages with a frozen artefact
  between them. The benchmark is generated once; judging re-reads the
  frozen samples, so a judging bug never costs a second round of
  generation.
- Every stage is resumable. Work already present in the run's JSONL log is
  skipped, so an interrupted run continues rather than paying twice.
- The budget guard halts BEFORE a call that would cross the ceiling, and
  signals a clean stop between samples at the soft limit, so a run never
  ends with a half-judged sample.
- Measured cost is reconciled from the JSONL at the end, preferring each
  provider's reported figure over the rate table.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from benchmark.generation import GenerationRunner, load_samples  # noqa: E402
from benchmark.robustness import RobustnessRunner, select_stratified_subset  # noqa: E402
from evaluation.differential import run_differential_test  # noqa: E402
from evaluation.run_logger import RunLogger  # noqa: E402
from extractor.ast_extractor import ASTDependencyExtractor  # noqa: E402
from labeller.ground_truth import GroundTruthLabeller  # noqa: E402
from neural.guardrail import NeuralGuardrail  # noqa: E402
from neural.hybrid import HybridGuardrail  # noqa: E402
from neural import live_clients as lc  # noqa: E402
from rules.spec import CBO_THRESHOLDS, PATTERN_NAMES, RuleSet  # noqa: E402
from symbolic.z3_guardrail import SymbolicGuardrail  # noqa: E402

PATTERNS = tuple(PATTERN_NAMES)
LEVELS = (1, 2, 3)
GENERATORS = ("claude", "deepseek")
STATED = (True, False)

JUDGE_MAX_TOKENS = 1024
ROBUSTNESS_MAX_TOKENS = 4096  # a reasoning judge spends budget before answering
GENERATION_MAX_TOKENS = 8192


# ---------------------------------------------------------------------------
# Planning and cost estimation
# ---------------------------------------------------------------------------


def plan_calls(samples_per_cell: int, patterns, levels, robustness_pattern: str | None) -> dict:
    """Count the calls the configured run will make, by model role and kind.

    Level 3 is judged once per CBO threshold, because the threshold is
    stated in the prompt and the two thresholds are separate conditions.
    """
    cells = len(patterns) * len(levels) * len(GENERATORS) * len(STATED)
    n_samples = cells * samples_per_cell
    per_generator = n_samples // len(GENERATORS)
    # ~1.5 attempts per accepted sample (section 3.4 cost model)
    gen_calls = max(1, int(round(per_generator * 1.5)))

    judged_conditions = 0
    for level in levels:
        n_at_level = len(patterns) * len(GENERATORS) * len(STATED) * samples_per_cell
        thresholds = len(CBO_THRESHOLDS) if level >= 3 else 1
        judged_conditions += n_at_level * thresholds
    votes = NeuralGuardrail.VOTES

    robustness_samples = 60 if robustness_pattern else 0

    return {
        "n_samples": n_samples,
        "cells": cells,
        "calls": {
            # (role, call kind) -> number of calls
            ("generator_a", "generation"): gen_calls,
            ("generator_b", "generation"): gen_calls,
            ("judge", "N-Raw"): judged_conditions * votes,
            ("judge", "N-Graph"): judged_conditions * votes,
            ("judge", "Hybrid"): int(n_samples * 0.5) * HybridGuardrail.VOTES,
            # the primary judge also re-judges the robustness subset
            ("judge", "robustness-N-Raw"): robustness_samples * votes,
            ("judge", "robustness-N-Graph"): robustness_samples * votes,
            ("robustness", "N-Raw"): robustness_samples * votes,
            ("robustness", "N-Graph"): robustness_samples * votes,
        },
    }


# Mean (input, output) tokens per call, measured from pilot run
# run-20260913-013916 rather than assumed. The two judge configurations
# differ by roughly a factor of five on input, because the dependency-graph
# serialisation is far more compact than the source it summarises, so a
# single averaged judge figure badly misprices the run.
TOKEN_PROFILE = {
    ("generator_a", "generation"): (430, 4100),
    ("generator_b", "generation"): (280, 1850),
    ("judge", "N-Raw"): (2530, 60),
    ("judge", "N-Graph"): (390, 30),
    ("judge", "Hybrid"): (530, 75),
    ("judge", "robustness-N-Raw"): (2530, 60),
    ("judge", "robustness-N-Graph"): (390, 30),
    # A reasoning model bills its reasoning as output even at low effort.
    ("robustness", "N-Raw"): (2530, 400),
    ("robustness", "N-Graph"): (390, 400),
}


def estimate_cost(plan: dict, specs: dict | None = None, profile: dict | None = None) -> dict:
    """Cost the plan from measured per-call-type token profiles."""
    specs = specs or lc.MODEL_SPECS
    profile = profile or TOKEN_PROFILE
    rows = []
    by_role: dict[str, dict] = {}
    total = 0.0
    for (role, kind), calls in plan["calls"].items():
        if not calls:
            continue
        spec = specs[role]
        tin, tout = profile[(role, kind)]
        cost = calls * spec.estimated_cost_usd(tin, tout)
        total += cost
        rows.append(
            {"role": role, "kind": kind, "model": spec.model_id, "calls": calls,
             "usd": round(cost, 3)}
        )
        entry = by_role.setdefault(role, {"model": spec.model_id, "calls": 0, "usd": 0.0})
        entry["calls"] += calls
        entry["usd"] += cost
    for entry in by_role.values():
        entry["usd"] = round(entry["usd"], 2)
    rows.sort(key=lambda r: -r["usd"])
    return {"rows": rows, "by_role": by_role, "total_usd": round(total, 2)}


# ---------------------------------------------------------------------------
# Resume support
# ---------------------------------------------------------------------------


def completed_conditions(log_path: Path) -> dict[tuple, dict]:
    """Read the run log and return the guardrail conditions already done.

    A condition is (sample_id, guardrail, level, cbo_threshold), mapped to
    the verdict recorded for it. Re-running the orchestrator continues an
    interrupted run instead of paying for the same judgments twice, and the
    stored verdict fills the result row so a resumed run's results file is
    as complete as an uninterrupted one's.
    """
    done: dict[tuple, dict] = {}
    if not log_path.exists():
        return done
    for line in log_path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("kind") == "guardrail_call":
            # FIRST record per condition wins. The main evaluation is logged
            # before any re-judgement of the same sample (the pre-fix
            # robustness stage of run-20260913-015029 logged its subset
            # re-judgements under the main Neural labels), so keeping the
            # first record reproduces the verdicts the run originally wrote.
            done.setdefault(
                (
                    record.get("sample_id"),
                    record.get("guardrail"),
                    record.get("level"),
                    record.get("cbo_threshold"),
                ),
                record.get("verdict") or {},
            )
    return done


def reconcile_cost(log_path: Path) -> dict:
    """Sum measured spend from the log, per model string.

    Provider-reported cost is preferred; calls without one are costed from
    the rate table and counted separately, so the run report states how
    much of the total is reported rather than estimated.
    """
    by_model: dict[str, dict] = defaultdict(
        lambda: {"calls": 0, "input": 0, "output": 0, "usd": 0.0, "estimated_calls": 0}
    )
    if not log_path.exists():
        return {"by_model": {}, "total_usd": 0.0}
    for line in log_path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("kind") != "api_call":
            continue
        model = record.get("model_string") or "unknown"
        usage = record.get("token_usage") or {}
        entry = by_model[model]
        entry["calls"] += 1
        entry["input"] += usage.get("input", 0)
        entry["output"] += usage.get("output", 0)
        reported = record.get("reported_cost_usd")
        if reported is not None:
            entry["usd"] += float(reported)
        else:
            rate_in, rate_out = lc.RATES_PER_MTOKEN.get(model, (5.0, 20.0))
            entry["usd"] += (
                usage.get("input", 0) * rate_in + usage.get("output", 0) * rate_out
            ) / 1_000_000
            entry["estimated_calls"] += 1
    total = sum(e["usd"] for e in by_model.values())
    return {
        "by_model": {m: {**e, "usd": round(e["usd"], 4)} for m, e in by_model.items()},
        "total_usd": round(total, 4),
    }


# ---------------------------------------------------------------------------
# Stages
# ---------------------------------------------------------------------------


def stage_generate(clients, logger, artifacts_dir, samples_per_cell, patterns, levels):
    """Generate every cell and freeze the artefacts.

    Resumes at CELL granularity. Any cell already filled in the frozen
    manifest is skipped, and the artefacts are re-frozen after each cell,
    so an interruption costs at most the cell in flight rather than every
    sample generated so far.
    """
    out = artifacts_dir / "benchmark"
    existing = load_samples(out) if (out / "manifest.json").exists() else []
    by_cell: dict[tuple, list] = defaultdict(list)
    for sample in existing:
        by_cell[
            (sample.generator, sample.pattern, sample.level, sample.constraints_stated)
        ].append(sample)
    if existing:
        full = sum(1 for v in by_cell.values() if len(v) >= samples_per_cell)
        print(f"  generation: {len(existing)} samples already frozen, "
              f"{full} cells complete")

    runners = {
        "claude": GenerationRunner(clients.generator_a, logger, artifacts_dir),
        "deepseek": GenerationRunner(clients.generator_b, logger, artifacts_dir),
    }

    def all_samples():
        return [s for cell in sorted(by_cell) for s in by_cell[cell]]

    def freeze():
        merged = runners["claude"]
        merged.exclusions = runners["claude"].exclusions + runners["deepseek"].exclusions
        merged.attempt_log = runners["claude"].attempt_log + runners["deepseek"].attempt_log
        merged.cell_summaries = (
            runners["claude"].cell_summaries + runners["deepseek"].cell_summaries
        )
        merged.persist(all_samples())

    for generator in GENERATORS:
        for pattern in patterns:
            for level in levels:
                for stated in STATED:
                    cell = (generator, pattern, level, stated)
                    have = len(by_cell[cell])
                    if have >= samples_per_cell:
                        continue
                    try:
                        clients.cost_guard.check_soft_limit()
                    except lc.BudgetSoftLimit as exc:
                        print(f"  generation: {exc}")
                        freeze()
                        return all_samples()
                    fresh = runners[generator].generate_cell(
                        generator=generator,
                        pattern=pattern,
                        level=level,
                        constraints_stated=stated,
                        n_samples=samples_per_cell - have,
                        start_index=have,
                    )
                    by_cell[cell].extend(fresh)
                    freeze()  # never lose more than one cell to an interruption
                    total = len(by_cell[cell])
                    flag = "" if total >= samples_per_cell else "  SHORT"
                    print(
                        f"  generated {generator}/{pattern}/L{level}/"
                        f"{'stated' if stated else 'omitted'}: "
                        f"{total}/{samples_per_cell}{flag}  "
                        f"(${clients.cost_guard.spent_usd:.3f} spent)"
                    )
    samples = all_samples()
    print(f"  generation: froze {len(samples)} samples to {out}")
    return samples


def stage_evaluate(clients, logger, samples, done, judge_max_tokens=JUDGE_MAX_TOKENS):
    """Run all three guardrails over the frozen samples."""
    results: list[dict] = []
    graphs = {}
    for sample in samples:
        graphs[sample.sample_id] = ASTDependencyExtractor(sample.pattern).extract(sample.sources)

    neural = {
        config: NeuralGuardrail(config, clients.judge, logger, max_tokens=judge_max_tokens)
        for config in ("N-Raw", "N-Graph")
    }
    hybrids = {
        p: HybridGuardrail(
            RuleSet.for_pattern(p), clients.judge, logger, stage2_max_tokens=judge_max_tokens
        )
        for p in PATTERNS
    }

    for i, sample in enumerate(samples, 1):
        try:
            clients.cost_guard.check_soft_limit()
        except lc.BudgetSoftLimit as exc:
            print(f"  evaluation: {exc} (stopped after {i - 1} samples)")
            break

        graph = graphs[sample.sample_id]
        rule_set = RuleSet.for_pattern(sample.pattern)
        labeller = GroundTruthLabeller(rule_set)
        symbolic = SymbolicGuardrail(rule_set)
        code = "\n\n".join(sample.sources.values())
        thresholds = CBO_THRESHOLDS if sample.level >= 3 else (CBO_THRESHOLDS[0],)

        for threshold in thresholds:
            truth = labeller.label(graph, sample.level, threshold)
            started = time.perf_counter()
            sym = symbolic.check(graph, sample.level, threshold)
            logger.log_guardrail_call(
                sample_id=sample.sample_id,
                guardrail="Symbolic",
                level=sample.level,
                cbo_threshold=threshold,
                verdict={"valid": sym.valid, "violated_rules": sym.violated_rules},
                execution_time_ms=(time.perf_counter() - started) * 1000,
            )
            row = {
                "sample_id": sample.sample_id,
                "pattern": sample.pattern,
                "level": sample.level,
                "generator": sample.generator,
                "constraints_stated": sample.constraints_stated,
                "cbo_threshold": threshold,
                "ground_truth_valid": truth.valid,
                "symbolic_valid": sym.valid,
            }
            for config, guardrail in neural.items():
                key = (sample.sample_id, f"Neural-{config}", sample.level, threshold)
                if key in done:  # judged on an earlier pass: reuse, do not re-pay
                    prior = done[key]
                    row[f"neural_{config}_valid"] = prior.get("valid")
                    row[f"neural_{config}_votes"] = prior.get("votes")
                    continue
                verdict = guardrail.judge(
                    sample.sample_id,
                    sample.pattern,
                    sample.level,
                    code=code if config == "N-Raw" else None,
                    graph=graph if config == "N-Graph" else None,
                    cbo_threshold=threshold,
                )
                row[f"neural_{config}_valid"] = verdict.valid
                row[f"neural_{config}_votes"] = verdict.votes

            hybrid_key = (sample.sample_id, "Hybrid", sample.level, threshold)
            if hybrid_key in done:
                prior = done[hybrid_key]
                row["hybrid_valid"] = prior.get("valid")
                # stage 2 runs exactly when stage 1 passes; the logged verdict
                # records stage1, so the flag is recoverable on resume
                row["hybrid_stage2_checked"] = prior.get("stage2_checked", bool(prior.get("stage1")))
            else:
                hv = hybrids[sample.pattern].check(
                    sample.sample_id, graph, sample.sources, sample.level, threshold
                )
                row["hybrid_valid"] = hv.valid
                row["hybrid_stage2_checked"] = hv.stage2_checked
            results.append(row)

        if i % 10 == 0 or i == len(samples):
            print(
                f"  evaluated {i}/{len(samples)} samples "
                f"(${clients.cost_guard.spent_usd:.3f} spent)"
            )
    return results, graphs


def stage_robustness(clients, logger, samples, graphs, pattern, seed, done=None):
    """Run the stratified 2x2 robustness check on one pattern."""
    pool = [
        {
            "sample_id": s.sample_id,
            "pattern": s.pattern,
            "level": s.level,
            "generator": s.generator,
            "constraints_stated": s.constraints_stated,
        }
        for s in samples
    ]
    try:
        subset = select_stratified_subset(pool, pattern, per_cell=20, seed=seed)
    except ValueError as exc:
        print(f"  robustness: SKIPPED — {exc}")
        return [], None

    by_id = {s.sample_id: s for s in samples}
    code_of = {
        s["sample_id"]: "\n\n".join(by_id[s["sample_id"]].sources.values()) for s in subset
    }
    graph_of = {s["sample_id"]: graphs[s["sample_id"]] for s in subset}

    already = {
        key for key in (done or {})
        if key[1].startswith("Robustness-")
    }
    if already:
        # The robustness votes are pre-registered and already in the log;
        # re-judging would append duplicate votes that the analysis must
        # then discard. The 2 x 2 is recomputed from the JSONL by
        # scripts/analyse_results.py, so nothing is lost by skipping here.
        print(f"  robustness: {len(already)} judgments already logged on this run id; SKIPPED")
        return [], None

    runner = RobustnessRunner(
        clients.judge,
        clients.robustness,
        logger,
        primary_max_tokens=JUDGE_MAX_TOKENS,
        robustness_max_tokens=ROBUSTNESS_MAX_TOKENS,
    )
    records = runner.run(subset, code_of, graph_of=graph_of)

    truth = {}
    for s in subset:
        sample = by_id[s["sample_id"]]
        rule_set = RuleSet.for_pattern(sample.pattern)
        label = GroundTruthLabeller(rule_set).label(
            graphs[sample.sample_id], sample.level, CBO_THRESHOLDS[0]
        )
        truth[sample.sample_id] = label.valid

    analysis = {
        config: RobustnessRunner.analyse_2x2(records, truth, config=config)
        for config in ("N-Raw", "N-Graph")
    }
    return records, analysis


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the plan and cost estimate; make no calls")
    parser.add_argument("--pilot", action="store_true",
                        help="tiny live run: 1 sample per cell, Clean Architecture, Level 1")
    parser.add_argument("--ceiling", type=float, default=8.0, help="hard budget ceiling in USD")
    parser.add_argument("--soft-fraction", type=float, default=0.9,
                        help="fraction of the ceiling at which to stop starting new samples")
    parser.add_argument("--samples-per-cell", type=int, default=5)
    parser.add_argument("--run-id", default=None, help="reuse an existing run id to resume")
    parser.add_argument("--artifacts", default="artifacts")
    parser.add_argument("--results", default="results/raw")
    parser.add_argument("--robustness-pattern", default="clean_architecture")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--request-interval", type=float,
                        default=lc.OPENROUTER_MIN_INTERVAL_SECONDS,
                        help="minimum seconds between OpenRouter calls per model "
                             "(new accounts are capped at 20 requests/minute)")
    parser.add_argument("--no-robustness", action="store_true")
    parser.add_argument("--generate-only", action="store_true",
                        help="stop after generation and the $0 differential test: no judging spend (B3 replication)")
    parser.add_argument("--judge", choices=("haiku", "luna"), default="haiku",
                        help="which model judges (N-Raw, N-Graph, Hybrid stage 2). "
                             "'luna' is the post-hoc sensitivity judge; the "
                             "pre-registered primary is haiku")
    parser.add_argument("--artifacts-from", default=None,
                        help="reuse another run's frozen benchmark READ-ONLY: no "
                             "generation, short cells left as they are")
    args = parser.parse_args()

    patterns = PATTERNS
    levels = LEVELS
    samples_per_cell = args.samples_per_cell
    if args.pilot:
        patterns = ("clean_architecture",)
        levels = (1,)
        samples_per_cell = 1

    robustness_pattern = None if (args.no_robustness or args.pilot) else args.robustness_pattern
    plan = plan_calls(samples_per_cell, patterns, levels, robustness_pattern)
    if args.artifacts_from:
        # nothing is generated; the plan's generation calls do not apply
        for key in list(plan["calls"]):
            if key[1] == "generation":
                plan["calls"][key] = 0
    if args.generate_only:
        # only generation is paid for; judging and robustness stages are skipped
        for key in list(plan["calls"]):
            if key[1] != "generation":
                plan["calls"][key] = 0
    specs = dict(lc.MODEL_SPECS)
    profile = dict(TOKEN_PROFILE)
    judge_max_tokens = JUDGE_MAX_TOKENS
    if args.judge == "luna":
        specs["judge"] = lc.LUNA
        judge_max_tokens = ROBUSTNESS_MAX_TOKENS
        # a reasoning judge bills its thinking as output, even at low effort
        for key in list(profile):
            if key[0] == "judge":
                profile[key] = (profile[key][0], 400)
    estimate = estimate_cost(plan, specs=specs, profile=profile)

    print()
    print(f"Plan: {plan['n_samples']} samples across {plan['cells']} cells")
    print(f"{'role':<13}{'call kind':<20}{'calls':>7}{'est. USD':>10}")
    for row in estimate["rows"]:
        print(f"{row['role']:<13}{row['kind']:<20}{row['calls']:>7}{row['usd']:>10.2f}")
    print(f"{'-' * 50}")
    for role, entry in estimate["by_role"].items():
        print(f"{role:<13}{entry['model']:<20}{entry['calls']:>7}{entry['usd']:>10.2f}")
    print(f"{'':<40}{estimate['total_usd']:>10.2f}  estimated total")
    print(f"{'':<40}{args.ceiling:>10.2f}  hard ceiling")
    openrouter_roles = {"generator_a"} | ({"judge"} if args.judge == "haiku" else set())
    openrouter_calls = sum(
        c for (role, _), c in plan["calls"].items() if role in openrouter_roles
    )
    pacing_minutes = openrouter_calls * args.request_interval / 60
    print(f"Pacing: {openrouter_calls} OpenRouter calls at "
          f"{args.request_interval:.1f}s apart is at least "
          f"{pacing_minutes:.0f} minutes of wall-clock.")
    print()

    if args.dry_run:
        print("Dry run: no calls made, nothing spent.")
        if estimate["total_usd"] > args.ceiling:
            print(f"WARNING: the estimate exceeds the ceiling; the run would halt early.")
        return 0

    if estimate["total_usd"] > args.ceiling:
        print(f"Refusing to start: estimate ${estimate['total_usd']:.2f} exceeds "
              f"ceiling ${args.ceiling:.2f}. Raise --ceiling or reduce --samples-per-cell.")
        return 1

    run_id = args.run_id or f"run-{time.strftime('%Y%m%d-%H%M%S')}"
    results_dir = Path(args.results)
    logger = RunLogger(run_id, results_dir=results_dir)
    artifacts_dir = Path(args.artifacts) / run_id
    done = completed_conditions(logger.path)
    if done:
        print(f"Resuming {run_id}: {len(done)} guardrail conditions already logged.")

    try:
        clients = lc.default_clients(
            ceiling_usd=args.ceiling,
            soft_fraction=args.soft_fraction,
            openrouter_interval=args.request_interval,
        )
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        print("Set the missing key in .env (see .env.example) and try again.")
        return 1

    already_spent = reconcile_cost(logger.path)["total_usd"]
    if already_spent:
        # The ceiling bounds the RUN, not one process. A resumed run starts
        # from what the log says has already been paid, so repeated resumes
        # cannot walk past the budget one process at a time.
        clients.cost_guard.spent_usd = already_spent
        print(f"Resumed budget: ${already_spent:.4f} already spent on this run id.")

    if args.judge == "luna":
        # The robustness client becomes the judge for every neural stage.
        # Its log rows carry its own model string, so the two judge runs
        # are distinguishable by model_string and by run id.
        clients.judge = clients.robustness
        print(f"Judge override: {clients.judge.model_id} judges N-Raw, N-Graph and "
              f"Hybrid stage 2 (max_tokens={judge_max_tokens}); pre-registered "
              f"primary judge is claude-haiku-4.5")

    if args.artifacts_from:
        artifacts_dir = Path(args.artifacts) / args.artifacts_from
    print(f"Run {run_id}: log {logger.path}, artefacts {artifacts_dir}")
    started = time.time()
    exit_code = 0
    try:
        if args.artifacts_from:
            print(f"Stage 1: generation SKIPPED; reusing frozen benchmark {artifacts_dir}")
            samples = load_samples(artifacts_dir / "benchmark")
            print(f"  loaded {len(samples)} frozen samples (read-only)")
        else:
            print("Stage 1: generation")
            samples = stage_generate(
                clients, logger, artifacts_dir, samples_per_cell, patterns, levels
            )
        if not samples:
            print("No samples generated; stopping.")
            return 1

        print("Stage 2: differential test (labeller vs Symbolic Guardrail)")
        diff = run_differential_test(
            [{"sample_id": s.sample_id, "pattern": s.pattern, "sources": s.sources}
             for s in samples],
            logger=logger,
        )
        print(f"  {diff.n_agreements}/{diff.n_comparisons} agreements, "
              f"{diff.n_disagreements} disagreements")

        robustness_analysis = None
        if args.generate_only:
            print("Stages 3-4: SKIPPED (--generate-only)")
            results = []
        else:
            print("Stage 3: guardrail evaluation")
            results, graphs = stage_evaluate(
                clients, logger, samples, done, judge_max_tokens=judge_max_tokens
            )
        if robustness_pattern and not args.generate_only:
            print("Stage 4: robustness check")
            _, robustness_analysis = stage_robustness(
                clients, logger, samples, graphs, robustness_pattern, args.seed,
                done=done,
            )
    except lc.BudgetExceeded as exc:
        print(f"\nHALTED ON BUDGET: {exc}")
        exit_code = 2
        results, robustness_analysis, diff = [], None, None
    except lc.ProviderError as exc:
        print(f"\nHALTED ON PROVIDER ERROR: {exc}")
        exit_code = 3
        results, robustness_analysis, diff = [], None, None

    measured = reconcile_cost(logger.path)
    summary = {
        "run_id": run_id,
        "elapsed_seconds": round(time.time() - started, 1),
        "guard": clients.cost_guard.report(),
        "measured_cost": measured,
        "differential": (
            {
                "comparisons": diff.n_comparisons,
                "agreements": diff.n_agreements,
                "disagreements": diff.n_disagreements,
            }
            if diff
            else None
        ),
        "robustness": robustness_analysis,
        "n_result_rows": len(results),
    }
    summary_path = results_dir / f"{run_id}-summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if results:
        rows_path = results_dir / f"{run_id}-results.json"
        rows_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"\nPer-sample results: {rows_path}")

    print(f"\nMeasured spend ${measured['total_usd']:.4f} of ceiling ${args.ceiling:.2f}")
    for model, entry in measured["by_model"].items():
        note = f"  ({entry['estimated_calls']} costed from the rate table)" if entry["estimated_calls"] else ""
        print(f"  {model:<34}{entry['calls']:>6} calls  ${entry['usd']:.4f}{note}")
    print(f"Summary: {summary_path}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
