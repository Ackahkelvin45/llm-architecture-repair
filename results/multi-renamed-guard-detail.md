# Guard-failure detail, multi set renamed (408 episodes, 3 repeats)

Methods removed across all episodes: {'original': 360}
Top-level definitions removed (role changes): {'seed': 844, 'original': 33}

| arm | removed seed-named methods | removed original methods | removed seed-named defs | removed original defs |
|---|---|---|---|---|
| bare | 0 | 117 | 226 | 18 |
| judge | 0 | 81 | 222 | 2 |
| solver_rule | 0 | 78 | 208 | 0 |
| solver_edge | 0 | 84 | 188 | 13 |

Episodes with any method removed: 271; of which only seed-named methods removed: 0

## Sensitivity: validity if removals of seed-named top-level definitions were forgiven

Per program, majority of repeats, as in the main table.

| arm | valid (strict) | valid if seed-only role failures forgiven | episodes deleting original public methods |
|---|---|---|---|
| bare | 3 | 4 | 70 |
| judge | 3 | 7 | 71 |
| solver_rule | 4 | 7 | 71 |
| solver_edge | 3 | 6 | 59 |
