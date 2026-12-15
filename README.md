# Detecting and Repairing Architectural Violations in LLM-Generated Code

Code for an MPhil thesis (Dept. of Computer Science, KNUST) that compares symbolic, neural and hybrid ways to **detect** violations of architectural rules (Clean Architecture, MVC, Hexagonal) in LLM-generated Python, and that **repairs** them with an SMT-based planner.

## What is here

**Detection.** Three guardrails over a dependency graph extracted from the AST:

- **Symbolic**: rules encoded as Z3 formulas. It also checks whether a rule set is jointly satisfiable and returns a minimal conflicting subset when it is not.
- **Neural**: an LLM judge, given either the raw code or the serialised graph.
- **Hybrid**: symbolic structural checking followed by a neural semantic check.

**Repair.** A planner states two restructuring operations as a weighted Z3 Optimize problem:

- **MOVE** relocates a definition.
- **INVERT** replaces a dependency with a Protocol port and injection.

The planner returns the minimum-cost plan, or proves that none exists by returning an unsat core. A deterministic executor (rope and AST templates, no LLM) applies the plan and re-checks the result. A repair counts as valid only if the checker, an independent labeller and the preservation guards all pass. The guards require that no classes, public methods or architectural roles were removed.

## Key results

| | Planner | LLM feedback loops (4 arms) |
|---|---|---|
| Programs with 3–6 interacting violations | **30 / 34** | 4–6 / 34 (Holm p < 10⁻⁶) |
| Natural LLM-generated violators | **56 / 58** | 46–55 / 58 |
| Median lines changed (natural) | **~20** | 67–73 |

- On the multi-violation set, the LLMs satisfied the checker in almost every attempt but deleted original public methods in 282 of 408 attempts. A pre-registered follow-up arm that also reported the preservation checks to the LLM reached 30/34.
- On the 180-program detection benchmark, the symbolic detector matched an independent labeller on 708/708 verdicts. The hybrid detector reached 0.98 accuracy. LLM judges ranged from 0.51 to 0.97 depending on the judge model.
- Median planner solve time is about 4 ms, and a plan is the same on every run.

Result tables are in [`results/`](results/), for example [`rq4-summary.md`](results/rq4-summary.md) and [`rq4-summary-multi.md`](results/rq4-summary-multi.md).

## Layout

```
src/
  extractor/   AST dependency-graph extraction (plus a bytecode cross-check)
  rules/       rule specifications per architectural pattern
  symbolic/    Z3 guardrail
  labeller/    independent ground-truth labeller
  neural/      LLM judge, hybrid guardrail, API clients
  repair/      planner (Z3 Optimize), executor, LLM repair loop, guards, oracle
  evaluation/  metrics, differential testing, run logging
scripts/       experiment runners, scoring and demos
tests/         pytest suite
artifacts/     benchmark programs: the frozen 180-sample set, seeded and multi-violation sets
results/       scored summaries (raw API logs are not included)
```

## Quick start

Requires Python 3.11+.

```sh
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -q                       # offline, no API keys needed
.venv/bin/python scripts/demo_repair.py             # repair one program with the planner ($0)
.venv/bin/python scripts/demo_guardrails.py         # symbolic guardrail vs ground truth ($0)
.venv/bin/python scripts/run_planner_eval.py --set natural
```

The LLM arms and judges need API keys. Copy `.env.example` to `.env` and fill it in.

## Author

Kelvin Ackah. Supervisors: Dr Rose-Mary Owusuaa Mensah Gyening and Dr Kate Takyi.
