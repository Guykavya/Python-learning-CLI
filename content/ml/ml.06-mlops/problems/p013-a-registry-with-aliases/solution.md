## Walk-through

| step | aliases | history | printed |
|---|---|---|---|
| two registers | | `[]` | `1 2` |
| `champion` to 1, `challenger` to 2 | `{champion: 1, challenger: 2}` | `[]` | `{1: ['champion'], 2: ['challenger']}` |
| `promote(2)` | `{champion: 2, challenger: 2}` | `[1]` | `{1: [], 2: ['challenger', 'champion']}` (the names are **sorted**: `challenger` before `champion`) |
| register `logreg-big` | | | `3` |
| `challenger` to 3 | `{champion: 2, challenger: 3}` | `[1]` | `{1: [], 2: ['champion'], 3: ['challenger']}` |
| `promote(3)` | `{champion: 3, challenger: 3}` | `[1, 2]` | `{1: [], 2: [], 3: ['challenger', 'champion']}` |
| `rollback()` | `champion` = 2 (popped) | `[1]` | `{1: [], 2: ['champion'], 3: ['challenger']}` |
| `rollback()` | `champion` = 1 | `[]` | `{1: ['champion'], 2: [], 3: ['challenger']}` |
| `rollback()` | `pop` from an empty list raises `IndexError` | `[]` | `nothing to roll back` |
| last `print` | `{'champion': 1, 'challenger': 3}` | `[]` | `{'champion': 1, 'challenger': 3} []` |

## The lesson

Serving code that asks for `models:/churn-model@champion` never changes; **promotion is one dictionary assignment**, and a rollback is
the same assignment with the old value, which is why `promote` records it. The aliases dictionary keeps the order in which the keys
were first created (`champion`, then `challenger`).
