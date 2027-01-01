# RQ4 summary (common valid-repair definition)

## b3 (n=17, LLM repeats scored=3)

| method | valid | valid mean (LLM) | mean rounds | LLM cost $ | lines median | modules median | new violations | oracle same/differs/n-a | laundering episodes |
|---|---|---|---|---|---|---|---|---|---|
| planner | 17/17 |  | 1 | 0.0 | 23 | 2 | 0 | 17/0/0 |  |
| planner+fallback | 17/17 |  | 1 | 0.0 | 23 | 2 | 0 | 17/0/0 |  |
| greedy-first | 17/17 |  | 1 | 0.0 | 23 | 2 | 0 | 17/0/0 |  |
| greedy-best | 17/17 |  |  | 0 |  |  |  | 0/0/0 |  |
| greedy-worst | 17/17 |  |  | 0 |  |  |  | 0/0/0 |  |
| bare | 11/17 | 0.686 | 1.53 | 0.225 | 80 | 2 | 2 | 34/1/16 | 8 |
| judge | 11/17 | 0.647 | 1.71 | 0.243 | 81 | 2 | 0 | 33/0/18 | 0 |
| solver_rule | 13/17 | 0.765 | 1.43 | 0.204 | 76 | 2 | 1 | 37/2/12 | 8 |
| solver_edge | 17/17 | 0.941 | 1 | 0.152 | 69.5 | 2.0 | 0 | 47/1/3 | 3 |

McNemar planner+fallback vs arm (Holm): bare: p=0.0312 (holm 0.125; planner-only 6, arm-only 0), judge: p=0.0312 (holm 0.125; planner-only 6, arm-only 0), solver_rule: p=0.125 (holm 0.25; planner-only 4, arm-only 0), solver_edge: p=1 (holm 1; planner-only 0, arm-only 0)
Cochran's Q = 20.44, p = 0.000408
- footprint lines vs bare: n=11, medians 25 vs 81, Wilcoxon p=0.000977, A12=0.00 CI (0.0, 0.0)
- footprint lines vs judge: n=11, medians 25 vs 82, Wilcoxon p=0.000977, A12=0.08 CI (0.0, 0.27)
- footprint lines vs solver_rule: n=13, medians 23 vs 84, Wilcoxon p=0.000244, A12=0.08 CI (0.0, 0.21)
- footprint lines vs solver_edge: n=17, medians 23 vs 64, Wilcoxon p=0.000843, A12=0.20 CI (0.05, 0.39)

