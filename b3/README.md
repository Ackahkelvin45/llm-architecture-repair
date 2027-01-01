# B3: held-out replication set

Everything for the B3 replication lives here, kept apart from the thesis results in `artifacts/` and `results/`,
which B3 never writes to.

| Path | What |
|---|---|
| `PREREGISTRATION.md` | The approved plan: what is run, what is measured, what counts as "the result changed" |
| `artifacts/b3-gen/benchmark/` | The newly generated programs |
| `results/raw/` | Generation log and repair episodes (`repair-b3*.jsonl`) |
| `results/` | Scored tables |

Commands, in order:

    # 1. cost estimate, no calls
    .venv/bin/python scripts/run_benchmark.py --dry-run --samples-per-cell 5 --no-robustness --generate-only --seed 1 --run-id b3-gen --artifacts b3/artifacts --results b3/results/raw
    # 2. generate (same flags, without --dry-run, plus --ceiling 8)
    # 3. repair: planner + LLM arms, 3 repeats
    .venv/bin/python scripts/run_repair.py --set b3 --run-id repair-b3 --repeats 3
