## Hint 1

After the two `set_alias` calls, which version carries which alias? What does `show` print for a version that has no alias?

## Hint 2

`promote(version)` first pushes the **old** champion onto `history`, then moves the alias. `rollback()` pops the **last** entry. Keep
a small list of `history` next to the aliases as you go.

## Hint 3

```text
after set_alias x2:   aliases {champion: 1, challenger: 2}  history []
promote(2):           history [1]      aliases {champion: 2, challenger: 2}
register logreg-big:  version 3        set_alias challenger 3 -> {champion: 2, challenger: 3}
promote(3):           history [1, 2]   champion 3        rollback: champion = 2, history [1]; rollback: champion = 1, history []
```
