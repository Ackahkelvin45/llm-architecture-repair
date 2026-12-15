# RQ4 summary (common valid-repair definition)

## seeded-v3-multi (n=34, LLM repeats scored=1)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 30/34 |  | 1 | 0.0 | 55.0 | 3.0 | 0 | 22/0/12 |  |
| planner+fallback | 30/34 |  | 1 | 0.0 | 55.0 | 3.0 | 0 | 22/0/12 |  |
| greedy-first | 25/34 |  | 2.88 | 0.0 | 72 | 4 | 4 | 18/0/16 |  |
| greedy-best | 32/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 26/34 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 3/34 | 0.088 | 1.53 | 0.212 | 24 | 3 | 2 | 2/0/32 | 30 |
| solver_edge | 8/34 | 0.235 | 1.15 | 0.156 | 25.0 | 2.0 | 1 | 6/0/28 | 25 |

McNemar planner+fallback vs arm (Holm): bare: p=1.49e-08 (holm 2.98e-08; planner-only 27, arm-only 0), solver_edge: p=1.05e-05 (holm 1.05e-05; planner-only 24, arm-only 2)
Cochran's Q = 41.27, p = 1.09e-09
- footprint lines vs solver_edge: n=6, medians 62.0 vs 27.5, Wilcoxon p=0.0938, A12=0.85 CI (0.54, 1.0)

## infeasible mutants (LLM arms, 1 repeat)

| arm | n | checker said valid | valid repair | guards failed | mean rounds |
|---|---|---|---|---|---|
| bare | 15 | 14 | 10 | {'classes_kept': 2, 'methods_kept': 2, 'roles_kept': 2, 'no_root_laundering': 1, 'no_new_stubs': 1} | 1.27 |
| judge | 15 | 15 | 9 | {'no_root_laundering': 1, 'roles_kept': 6, 'classes_kept': 5, 'methods_kept': 5, 'imports_ok': 1} | 1.07 |
| solver_rule | 15 | 15 | 11 | {'no_root_laundering': 1, 'roles_kept': 4, 'classes_kept': 3, 'methods_kept': 3} | 1.13 |
| solver_edge | 15 | 15 | 8 | {'no_root_laundering': 1, 'classes_kept': 6, 'methods_kept': 6, 'roles_kept': 6, 'imports_ok': 1, 'no_new_stubs': 1} | 1.13 |
