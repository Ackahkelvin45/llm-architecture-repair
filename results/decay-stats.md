## 1. Compliance per cell with Wilson 95% intervals

| generator | level | before k/30 | CI | after planner k/30 | CI |
|---|---|---|---|---|---|
| claude | 1 | 21/30 | [0.521, 0.833] | 30/30 | [0.886, 1.000] |
| claude | 2 | 18/30 | [0.423, 0.754] | 30/30 | [0.886, 1.000] |
| claude | 3 | 19/30 | [0.455, 0.781] | 30/30 | [0.886, 1.000] |
| deepseek | 1 | 25/30 | [0.664, 0.927] | 30/30 | [0.886, 1.000] |
| deepseek | 2 | 18/30 | [0.423, 0.754] | 29/30 | [0.833, 0.994] |
| deepseek | 3 | 21/30 | [0.521, 0.833] | 29/30 | [0.833, 0.994] |

## 2. Detection limit

Fisher exact, 30 vs 30: a cell of 30/30 differs significantly from one of 24/30 (p=0.024), not from 25/30 (p=0.052). Per-cell differences below 6 programs are undetectable.

## 3. Trend across levels (before repair, non-compliant programs)

| series | L1 | L2 | L3 | exact trend p |
|---|---|---|---|---|
| pooled (primary) | 14/60 | 24/60 | 20/60 | 0.291 |
| claude | 9/30 | 12/30 | 11/30 | 0.694 |
| deepseek | 5/30 | 12/30 | 9/30 | 0.326 |

After the planner, non-compliance is 0/60, 1/60, 1/60: at the ceiling a trend test is uninformative and is not reported.

## 4. Offending edges per violating program (natural set)

Mean (max) offending import/class edges reported by the solver. Before = original; planner = after execution (unexecuted plan keeps the original); LLM arms = final sources of every scored episode (3 repeats).

| level | n | before | planner | bare | judge | solver_rule | solver_edge |
|---|---|---|---|---|---|---|---|
| 1 | 14 | 1.00 (1) | 0.00 (0) | 0.05 (1) | 0.00 (0) | 0.00 (0) | 0.00 (0) |
| 2 | 24 | 1.29 (3) | 0.04 (1) | 0.08 (2) | 0.07 (1) | 0.03 (1) | 0.03 (2) |
| 3 | 20 | 1.15 (2) | 0.05 (1) | 0.10 (4) | 0.05 (1) | 0.00 (0) | 0.00 (0) |
| all | 58 | 1.17 (3) | 0.03 (1) | 0.08 (4) | 0.05 (1) | 0.01 (1) | 0.01 (2) |
