# Multi-violation set, renamed (3 LLM repeats): valid repairs by number of violated rules k

LLM validity per program = majority of repeats.

| k | n | planner | greedy-first | bare | judge | solver_rule | solver_edge |
|---|---|---|---|---|---|---|---|
| 3 | 7 | 7 | 7 | 0 | 1 | 0 | 1 |
| 4 | 18 | 15 | 12 | 1 | 2 | 4 | 1 |
| 5 | 8 | 8 | 7 | 2 | 0 | 0 | 1 |
| 6 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| all | 34 | 31 | 27 | 3 | 3 | 4 | 3 |

## Per episode (all repeats): checker passed but repair invalid

| arm | episodes | Z3 clean at end | valid | Z3-clean but invalid | laundering flagged |
|---|---|---|---|---|---|
| bare | 102 | 99 | 17 | 82 | 82 |
| judge | 102 | 101 | 15 | 86 | 86 |
| solver_rule | 102 | 102 | 20 | 82 | 82 |
| solver_edge | 102 | 100 | 22 | 78 | 78 |

Laundering kinds: {'methods_kept': 269, 'roles_kept': 317, 'no_root_laundering': 46, 'no_new_stubs': 5, 'imports_ok': 8, 'classes_kept': 8, 'properties_kept': 2}
