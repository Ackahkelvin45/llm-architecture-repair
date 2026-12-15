# RQ4 summary (common valid-repair definition)

## natural (n=58, LLM repeats scored=1)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 56/58 |  | 1 | 0.0 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| planner+fallback | 56/58 |  | 1 | 0.004 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| greedy-first | 56/58 |  | 1 | 0.0 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| greedy-best | 56/58 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 56/58 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 36/58 | 0.621 | 1.53 | 0.346 | 66.5 | 3.0 | 2 | 34/1/23 | 13 |
| solver_edge | 48/58 | 0.828 | 1.28 | 0.272 | 50.5 | 2.0 | 2 | 45/2/11 | 8 |

McNemar planner+fallback vs arm (Holm): bare: p=3.59e-05 (holm 7.18e-05; planner-only 22, arm-only 2), solver_edge: p=0.0386 (holm 0.0386; planner-only 10, arm-only 2)
Cochran's Q = 21.71, p = 1.93e-05
- footprint lines vs bare: n=34, medians 21.0 vs 66.5, Wilcoxon p=5.43e-07, A12=0.07 CI (0.02, 0.14)
- footprint lines vs solver_edge: n=46, medians 21.0 vs 50.5, Wilcoxon p=1.65e-06, A12=0.28 CI (0.17, 0.4)

## infeasible mutants (LLM arms, 1 repeat)

| arm | n | checker said valid | valid repair | guards failed | mean rounds |
|---|---|---|---|---|---|
| bare | 15 | 14 | 10 | {'classes_kept': 2, 'methods_kept': 2, 'roles_kept': 2, 'no_root_laundering': 1, 'no_new_stubs': 1} | 1.27 |
| judge | 15 | 15 | 9 | {'no_root_laundering': 1, 'roles_kept': 6, 'classes_kept': 5, 'methods_kept': 5, 'imports_ok': 1} | 1.07 |
| solver_rule | 15 | 15 | 11 | {'no_root_laundering': 1, 'roles_kept': 4, 'classes_kept': 3, 'methods_kept': 3} | 1.13 |
| solver_edge | 15 | 15 | 8 | {'no_root_laundering': 1, 'classes_kept': 6, 'methods_kept': 6, 'roles_kept': 6, 'imports_ok': 1, 'no_new_stubs': 1} | 1.13 |
