# Multi-violation set, stage2 (3 LLM repeats): valid repairs by number of violated rules k

LLM validity per program = majority of repeats.

| k | n | planner | greedy-first | bare | judge | solver_rule | solver_edge |
|---|---|---|---|---|---|---|---|
| 3 | 7 | 6 | 6 | 1 | 1 | 0 | 0 |
| 4 | 18 | 15 | 11 | 3 | 2 | 4 | 4 |
| 5 | 8 | 8 | 7 | 1 | 1 | 1 | 2 |
| 6 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| all | 34 | 30 | 25 | 5 | 4 | 5 | 6 |

## Per episode (all repeats): checker passed but repair invalid

| arm | episodes | Z3 clean at end | valid | Z3-clean but invalid | laundering flagged |
|---|---|---|---|---|---|
| bare | 102 | 99 | 18 | 81 | 81 |
| judge | 102 | 102 | 16 | 86 | 86 |
| solver_rule | 102 | 102 | 23 | 79 | 79 |
| solver_edge | 102 | 102 | 26 | 76 | 76 |

Laundering kinds: {'methods_kept': 281, 'roles_kept': 303, 'imports_ok': 9, 'no_root_laundering': 42, 'no_new_stubs': 9, 'classes_kept': 15, 'properties_kept': 2}
