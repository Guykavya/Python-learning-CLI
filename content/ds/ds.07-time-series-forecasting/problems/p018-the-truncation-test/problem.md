# The truncation test

Chapter section 6.2. A feature at time `t` is honest only if it could have been computed **at time `t`**. The mechanical test: compute the features on the full series, then on the series
**cut at `t`**, and compare the row at `t`. If a value differs, that feature used something that happens after `t`.

Write `assert_no_lookahead(make_features, series, cuts=(300, 500, 700), tol=1e-9)`:

- `make_features(series)` returns a DataFrame with the same index as `series` (a feature table).
- Compute `full = make_features(series)`. For each cut `t` in `cuts` (in the given order) compute `part = make_features(series.iloc[: t + 1])` and compare `full.iloc[t]` with `part.iloc[t]`
  value by value: they are the same if `np.isclose(a, b, atol=tol, equal_nan=True)` (two `NaN`s agree).
- At the **first cut** where some column differs, raise `AssertionError` with a message that names **the cut and every offending column**, for example
  `look-ahead at cut 500: ['next_day', 'roll7_centred']` (columns in the table's order).
- If no cut shows a difference, return `None`.

**Know the limit of this test.** The truncated series still contains `s[t]`, so a feature that uses today's own value (for example `s.rolling(7).mean()` without a shift) looks the same in both tables and is **not** caught.
The test only sees what happens *after* `t`. When row `t` is meant to predict `s[t]`, add a second check (problem p019): change `s[t]` and see whether row `t` moves.

## Example

```text
good_features: lag1, lag7, roll7_past          ->  returns None
leaky_features: + roll7_centred, next_day, global_scaled   ->  AssertionError: look-ahead at cut 300: ['roll7_centred', 'next_day', 'global_scaled']
```

<details><summary>The feature functions and the holdout the tests use</summary>

```python
def good_features(s):
    return pd.DataFrame({"lag1": s.shift(1), "lag7": s.shift(7), "roll7_past": s.shift(1).rolling(7).mean()})

def leaky_features(s):
    f = good_features(s)
    f["roll7_centred"] = s.rolling(7, center=True).mean()      # uses 3 future days
    f["next_day"] = s.shift(-1)                                # the plainest leak
    f["global_scaled"] = (s - s.mean()) / s.std()              # statistics of the whole series
    return f
```

</details>
