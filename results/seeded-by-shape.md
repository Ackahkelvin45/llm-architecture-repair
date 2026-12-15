# Seeded set (85) by mutant shape: valid repairs, LLM arms majority of 3 repeats

| shape | n | planner | greedy-first | bare | judge | solver_rule | solver_edge |
|---|---|---|---|---|---|---|---|
| forbidden_ref | 40 | 40 | 40 | 38 | 39 | 37 | 39 |
| chain | 15 | 15 | 14 | 0 | 0 | 0 | 0 |
| fanout | 15 | 15 | 15 | 15 | 15 | 15 | 15 |
| cbo | 15 | 14 | 14 | 14 | 14 | 13 | 15 |
| all without chain | 70 | 69 | 69 | 67 | 68 | 65 | 69 |
| all | 85 | 84 | 83 | 67 | 68 | 65 | 69 |

Without the 15 chain mutants, exact McNemar planner vs arm (planner-only / arm-only / p):

- bare: 3 / 1 / p = 0.625
- judge: 2 / 1 / p = 1.000
- solver_rule: 5 / 1 / p = 0.219
- solver_edge: 1 / 1 / p = 1.000
