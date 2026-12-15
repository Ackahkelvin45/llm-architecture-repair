# RQ4 summary (common valid-repair definition)

## seeded-v3-multi (n=34, LLM repeats scored=3)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 30/34 |  | 1 | 0.0 | 55.0 | 3.0 | 0 | 22/0/12 |  |
| planner+fallback | 30/34 |  | 1 | 0.0 | 55.0 | 3.0 | 0 | 22/0/12 |  |
| greedy-first | 25/34 |  | 2.88 | 0.0 | 72 | 4 | 4 | 18/0/16 |  |
| greedy-best | 32/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 26/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 5/34 | 0.176 | 1.39 | 0.528 | 45.0 | 3.0 | 9 | 13/0/89 | 81 |
| judge | 4/34 | 0.157 | 1.13 | 0.399 | 37.0 | 2.0 | 0 | 14/0/88 | 86 |
| solver_rule | 5/34 | 0.225 | 1.21 | 0.395 | 29 | 2 | 1 | 21/0/81 | 79 |
| solver_edge | 6/34 | 0.255 | 1.17 | 0.382 | 24.0 | 2.0 | 3 | 21/2/79 | 76 |

McNemar planner+fallback vs arm (Holm): bare: p=5.96e-08 (holm 2.38e-07; planner-only 25, arm-only 0), judge: p=2.16e-07 (holm 4.32e-07; planner-only 27, arm-only 1), solver_rule: p=5.96e-08 (holm 2.38e-07; planner-only 25, arm-only 0), solver_edge: p=8.05e-07 (holm 8.05e-07; planner-only 25, arm-only 1)
Cochran's Q = 67.84, p = 6.49e-14

## infeasible mutants (LLM arms, 1 repeat)

| arm | n | checker said valid | valid repair | guards failed | mean rounds |
|---|---|---|---|---|---|
| bare | 15 | 14 | 10 | {'classes_kept': 2, 'methods_kept': 2, 'roles_kept': 2, 'no_root_laundering': 1, 'no_new_stubs': 1} | 1.27 |
| judge | 15 | 15 | 9 | {'no_root_laundering': 1, 'roles_kept': 6, 'classes_kept': 5, 'methods_kept': 5, 'imports_ok': 1} | 1.07 |
| solver_rule | 15 | 15 | 11 | {'no_root_laundering': 1, 'roles_kept': 4, 'classes_kept': 3, 'methods_kept': 3} | 1.13 |
| solver_edge | 15 | 15 | 8 | {'no_root_laundering': 1, 'classes_kept': 6, 'methods_kept': 6, 'roles_kept': 6, 'imports_ok': 1, 'no_new_stubs': 1} | 1.13 |
