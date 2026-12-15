# RQ4 summary (common valid-repair definition)

## seeded-v3-multi-renamed (n=34, LLM repeats scored=3)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 31/34 |  | 1 | 0.0 | 55 | 3 | 0 | 23/0/11 |  |
| planner+fallback | 31/34 |  | 1 | 0.0 | 55 | 3 | 0 | 23/0/11 |  |
| greedy-first | 27/34 |  | 2.94 | 0.0 | 71 | 4 | 4 | 20/0/14 |  |
| greedy-best | 33/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 27/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 3/34 | 0.167 | 1.25 | 0.423 | 47 | 3 | 0 | 10/2/90 | 82 |
| judge | 3/34 | 0.147 | 1.09 | 0.367 | 30 | 2 | 0 | 9/1/92 | 86 |
| solver_rule | 4/34 | 0.196 | 1.16 | 0.369 | 28.5 | 2.0 | 0 | 17/0/85 | 82 |
| solver_edge | 3/34 | 0.216 | 1.22 | 0.394 | 36.0 | 3.0 | 1 | 12/1/89 | 78 |

McNemar planner+fallback vs arm (Holm): bare: p=7.45e-09 (holm 2.98e-08; planner-only 28, arm-only 0), judge: p=7.45e-09 (holm 2.98e-08; planner-only 28, arm-only 0), solver_rule: p=1.49e-08 (holm 2.98e-08; planner-only 27, arm-only 0), solver_edge: p=7.45e-09 (holm 2.98e-08; planner-only 28, arm-only 0)
Cochran's Q = 88.11, p = 3.31e-18

## infeasible mutants (LLM arms, 1 repeat)

| arm | n | checker said valid | valid repair | guards failed | mean rounds |
|---|---|---|---|---|---|
| bare | 15 | 14 | 10 | {'classes_kept': 2, 'methods_kept': 2, 'roles_kept': 2, 'no_root_laundering': 1, 'no_new_stubs': 1} | 1.27 |
| judge | 15 | 15 | 9 | {'no_root_laundering': 1, 'roles_kept': 6, 'classes_kept': 5, 'methods_kept': 5, 'imports_ok': 1} | 1.07 |
| solver_rule | 15 | 15 | 11 | {'no_root_laundering': 1, 'roles_kept': 4, 'classes_kept': 3, 'methods_kept': 3} | 1.13 |
| solver_edge | 15 | 15 | 8 | {'no_root_laundering': 1, 'classes_kept': 6, 'methods_kept': 6, 'roles_kept': 6, 'imports_ok': 1, 'no_new_stubs': 1} | 1.13 |
