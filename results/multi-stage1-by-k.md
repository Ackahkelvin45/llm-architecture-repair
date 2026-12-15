# Multi-violation set, stage 1 (1 LLM repeat): valid repairs by number of violated rules k

| k | n | planner | greedy-first | bare | judge | solver_rule | solver_edge |
|---|---|---|---|---|---|---|---|
| 3 | 7 | 6 | 6 | 2 | 3 | 2 | 2 |
| 4 | 18 | 15 | 11 | 6 | 1 | 6 | 5 |
| 5 | 8 | 8 | 7 | 1 | 0 | 1 | 2 |
| 6 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| all | 34 | 30 | 25 | 9 | 4 | 9 | 9 |

## Checker passed but repair invalid (guards or labeller), per arm

| arm | episodes | Z3 clean at end | valid | Z3-clean but invalid | laundering flagged |
|---|---|---|---|---|---|
| bare | 34 | 33 | 9 | 24 | 24 |
| judge | 34 | 34 | 4 | 30 | 30 |
| solver_rule | 34 | 34 | 9 | 25 | 25 |
| solver_edge | 34 | 34 | 9 | 25 | 25 |

Laundering kinds: {'methods_kept': 91, 'roles_kept': 98, 'no_root_laundering': 14, 'imports_ok': 3, 'classes_kept': 5, 'properties_kept': 1, 'no_new_stubs': 3}
