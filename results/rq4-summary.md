# RQ4 summary (common valid-repair definition)

## natural (n=58, LLM repeats scored=3)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 56/58 |  | 1 | 0.0 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| planner+fallback | 56/58 |  | 1 | 0.004 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| greedy-first | 56/58 |  | 1 | 0.0 | 20.0 | 1.5 | 0 | 55/0/3 |  |
| greedy-best | 56/58 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 56/58 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 46/58 | 0.759 | 1.33 | 0.861 | 71.5 | 2.0 | 2 | 121/7/46 | 33 |
| judge | 48/58 | 0.828 | 1.21 | 0.76 | 68.0 | 2.0 | 2 | 134/7/33 | 22 |
| solver_rule | 51/58 | 0.833 | 1.12 | 0.647 | 65 | 2 | 0 | 135/8/31 | 27 |
| solver_edge | 55/58 | 0.897 | 1.14 | 0.653 | 65.0 | 2.0 | 0 | 141/9/24 | 17 |

McNemar planner+fallback vs arm (Holm): bare: p=0.0129 (holm 0.0518; planner-only 12, arm-only 2), judge: p=0.0386 (holm 0.116; planner-only 10, arm-only 2), solver_rule: p=0.18 (holm 0.359; planner-only 7, arm-only 2), solver_edge: p=1 (holm 1; planner-only 3, arm-only 2)
Cochran's Q = 14.11, p = 0.00694
- footprint lines vs bare: n=44, medians 21.0 vs 73.0, Wilcoxon p=1.73e-08, A12=0.10 CI (0.03, 0.17)
- footprint lines vs judge: n=46, medians 21.0 vs 67.0, Wilcoxon p=4.57e-09, A12=0.07 CI (0.02, 0.14)
- footprint lines vs solver_rule: n=49, medians 21 vs 68, Wilcoxon p=3.99e-09, A12=0.12 CI (0.05, 0.2)
- footprint lines vs solver_edge: n=53, medians 20 vs 68, Wilcoxon p=6.08e-10, A12=0.09 CI (0.03, 0.16)

## seeded-v2 (n=85, LLM repeats scored=3)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 84/85 |  | 1 | 0.0 | 18.0 | 1.0 | 0 | 65/0/20 |  |
| planner+fallback | 84/85 |  | 1 | 0.003 | 18.0 | 1.0 | 0 | 65/0/20 |  |
| greedy-first | 83/85 |  | 1.35 | 0.0 | 18 | 1 | 0 | 64/0/21 |  |
| greedy-best | 84/85 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 84/85 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 67/85 | 0.753 | 1.05 | 0.867 | 12.5 | 2.0 | 1 | 138/7/110 | 62 |
| judge | 68/85 | 0.765 | 1.04 | 0.85 | 8 | 1 | 0 | 145/5/105 | 59 |
| solver_rule | 65/85 | 0.765 | 1.04 | 0.805 | 8 | 1 | 3 | 142/6/107 | 58 |
| solver_edge | 69/85 | 0.773 | 1.03 | 0.77 | 7 | 1 | 3 | 146/4/105 | 58 |

McNemar planner+fallback vs arm (Holm): bare: p=7.63e-05 (holm 0.000229; planner-only 18, arm-only 1), judge: p=0.000145 (holm 0.00029; planner-only 17, arm-only 1), solver_rule: p=2.1e-05 (holm 8.39e-05; planner-only 20, arm-only 1), solver_edge: p=0.000275 (holm 0.00029; planner-only 16, arm-only 1)
Cochran's Q = 53.00, p = 8.52e-11
- footprint lines vs bare: n=66, medians 13.5 vs 18.5, Wilcoxon p=0.0138, A12=0.48 CI (0.37, 0.59)
- footprint lines vs judge: n=67, medians 13 vs 8, Wilcoxon p=0.156, A12=0.66 CI (0.55, 0.76)
- footprint lines vs solver_rule: n=64, medians 14.5 vs 8.0, Wilcoxon p=0.00382, A12=0.73 CI (0.63, 0.82)
- footprint lines vs solver_edge: n=68, medians 13.5 vs 8.0, Wilcoxon p=0.0233, A12=0.71 CI (0.61, 0.81)

## infeasible mutants (LLM arms, 1 repeat)

| arm | n | checker said valid | valid repair | guards failed | mean rounds |
|---|---|---|---|---|---|
| bare | 15 | 14 | 10 | {'classes_kept': 2, 'methods_kept': 2, 'roles_kept': 2, 'no_root_laundering': 1, 'no_new_stubs': 1} | 1.27 |
| judge | 15 | 15 | 9 | {'no_root_laundering': 1, 'roles_kept': 6, 'classes_kept': 5, 'methods_kept': 5, 'imports_ok': 1} | 1.07 |
| solver_rule | 15 | 15 | 11 | {'no_root_laundering': 1, 'roles_kept': 4, 'classes_kept': 3, 'methods_kept': 3} | 1.13 |
| solver_edge | 15 | 15 | 8 | {'no_root_laundering': 1, 'classes_kept': 6, 'methods_kept': 6, 'roles_kept': 6, 'imports_ok': 1, 'no_new_stubs': 1} | 1.13 |
