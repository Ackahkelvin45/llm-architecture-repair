
### All programs (stated + omitted)

| generator | level | n | violating | before | after planner | after bare | after judge | after solver_rule | after solver_edge |
|---|---|---|---|---|---|---|---|---|---|
| claude | 1 | 30 | 9 | 0.700 | 1.000 | 1.000 | 0.967 | 0.933 | 0.967 |
| claude | 2 | 30 | 12 | 0.600 | 1.000 | 0.867 | 0.933 | 0.900 | 1.000 |
| claude | 3 | 30 | 11 | 0.633 | 1.000 | 0.900 | 0.933 | 0.967 | 0.967 |
| deepseek | 1 | 30 | 5 | 0.833 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| deepseek | 2 | 30 | 12 | 0.600 | 0.967 | 0.900 | 0.900 | 0.967 | 0.967 |
| deepseek | 3 | 30 | 9 | 0.700 | 0.967 | 0.933 | 0.933 | 1.000 | 1.000 |

### stated rules only

| generator | level | n | violating | before | after planner | after bare | after judge | after solver_rule | after solver_edge |
|---|---|---|---|---|---|---|---|---|---|
| claude | 1 | 15 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| claude | 2 | 15 | 2 | 0.867 | 1.000 | 0.867 | 0.867 | 0.933 | 1.000 |
| claude | 3 | 15 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| deepseek | 1 | 15 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| deepseek | 2 | 15 | 3 | 0.800 | 0.933 | 1.000 | 1.000 | 1.000 | 1.000 |
| deepseek | 3 | 15 | 4 | 0.733 | 1.000 | 0.933 | 0.933 | 1.000 | 1.000 |

### omitted rules only

| generator | level | n | violating | before | after planner | after bare | after judge | after solver_rule | after solver_edge |
|---|---|---|---|---|---|---|---|---|---|
| claude | 1 | 15 | 9 | 0.400 | 1.000 | 1.000 | 0.933 | 0.867 | 0.933 |
| claude | 2 | 15 | 10 | 0.333 | 1.000 | 0.867 | 1.000 | 0.867 | 1.000 |
| claude | 3 | 15 | 11 | 0.267 | 1.000 | 0.800 | 0.867 | 0.933 | 0.933 |
| deepseek | 1 | 15 | 5 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| deepseek | 2 | 15 | 9 | 0.400 | 1.000 | 0.800 | 0.800 | 0.933 | 0.933 |
| deepseek | 3 | 15 | 5 | 0.667 | 0.933 | 0.933 | 0.933 | 1.000 | 1.000 |

Unrepaired:
  planner 2 ['deepseek-hexagonal-L2-stated-003', 'deepseek-mvc-L3-omitted-005']
  bare 12 
  judge 10 
  solver_rule 7 
  solver_edge 3 ['claude-hexagonal-L1-omitted-000', 'claude-hexagonal-L3-omitted-001', 'deepseek-mvc-L2-omitted-009']
