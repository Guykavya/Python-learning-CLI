## Hint 1

A cut at `t` keeps the rows `0 … t`, which is `series.iloc[: t + 1]`. Which row of the two tables do you compare, and why is that the row where a look-ahead would show?

## Hint 2

```text
full = make_features(series)
for t in cuts:
    part = make_features(series.iloc[:t+1])
    differs = ~isclose(full.iloc[t], part.iloc[t], atol=tol, equal_nan=True)
    if differs.any(): raise AssertionError(f"look-ahead at cut {t}: {names of the differing columns}")
return None
```
