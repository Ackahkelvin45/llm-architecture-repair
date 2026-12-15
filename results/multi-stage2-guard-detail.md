# Guard-failure detail, multi set stage2 (408 episodes, 3 repeats)

Methods removed across all episodes: {'original': 380}
Top-level definitions removed (role changes): {'seed': 738, 'original': 94}

| arm | removed seed-named methods | removed original methods | removed seed-named defs | removed original defs |
|---|---|---|---|---|
| bare | 0 | 87 | 176 | 19 |
| judge | 0 | 88 | 191 | 10 |
| solver_rule | 0 | 104 | 195 | 31 |
| solver_edge | 0 | 101 | 176 | 34 |

Episodes with any method removed: 282; of which only seed-named methods removed: 0

## Sensitivity: validity if removals of seed-named top-level definitions were forgiven

Per program, majority of repeats, as in the main table.

| arm | valid (strict) | valid if seed-only role failures forgiven | episodes deleting original public methods |
|---|---|---|---|
| bare | 5 | 8 | 68 |
| judge | 4 | 5 | 74 |
| solver_rule | 5 | 9 | 71 |
| solver_edge | 6 | 9 | 69 |
