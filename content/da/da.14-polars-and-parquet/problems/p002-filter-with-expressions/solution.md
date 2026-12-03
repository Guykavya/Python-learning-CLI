## Approach

Two boolean expressions joined with `&`. `is_in` tests membership in a list. A comparison with a null gives null, and `filter` keeps only rows where the condition is `True`, so null totals drop out without extra code.

## Code

```python
import polars as pl


def big_orders(df, min_total, countries):
    return df.filter(
        (pl.col("total") >= min_total) & pl.col("country").is_in(countries)
    )
```

## Complexity

O(n) for n rows. Polars evaluates both comparisons column by column.

## Another way

`df.filter(pl.col("total") >= min_total, pl.col("country").is_in(countries))` passes the conditions as separate arguments, which Polars combines with "and". Use `|` instead of `&` for "or".
