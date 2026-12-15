# Guard-failure detail, multi set stage 1

Methods removed across all 136 episodes: {'original': 130}
Role changes across all episodes: {'seed': 242, 'original': 31}

| arm | removed seed-named methods | removed original methods | role changes seed | role changes original |
|---|---|---|---|---|
| bare | 0 | 42 | 52 | 18 |
| judge | 0 | 30 | 67 | 1 |
| solver_rule | 0 | 30 | 61 | 6 |
| solver_edge | 0 | 28 | 62 | 6 |

Episodes with any method removed: 92; of which only seed-named methods removed: 0

## Sensitivity: validity if removals of seed-named top-level definitions were forgiven

| arm | valid (strict) | valid if seed-only role failures forgiven | episodes deleting original public methods |
|---|---|---|---|
| bare | 9 | 9 | 23 |
| judge | 4 | 6 | 26 |
| solver_rule | 9 | 12 | 21 |
| solver_edge | 9 | 11 | 22 |
