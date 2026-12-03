## The three bugs

1. **Fills before flagging.** After `fill_null(0.0)` no null is left, so any test for missing values finds nothing. The flag must come from the original column.
2. **`== None`.** In Polars `pl.col("score") == None` is `null` on every row (a comparison with null is null), not `True` where the value is missing. Use `is_null()`.
3. **Wrong dtype.** `cast(pl.Int8)` turns the flag into 0/1 numbers (and the nulls from bug 2 stay null). A flag is `Boolean`.

## Code

```python
import polars as pl


def fill_and_flag(df):
    return df.with_columns(
        pl.col("score").is_null().alias("was_missing"),
        pl.col("score").fill_null(0.0),
    )
```

Because the two expressions of one `with_columns` run side by side on the original frame, `was_missing` sees the nulls even though `score` is filled in the same call. The new column is appended last and `score` keeps its place.

## Complexity

O(n), two passes over one column.

## Another way

Two separate calls work too, as long as the flag call comes **first**. `fill_nan` is a different tool: it handles NaN, not null.
