## Approach

Parse, truncate, drop the nulls, count per week, sort. `strict=False` makes impossible dates (`2026-02-30`) and junk text null instead of raising. `pl.len()` counts the rows of each group.

## Code

```python
import polars as pl


def weekly_counts(df):
    week = pl.col("ordered").str.to_date("%Y-%m-%d", strict=False).dt.truncate("1w")
    return (
        df.select(week.alias("week"))
        .drop_nulls()
        .group_by("week")
        .agg(pl.len().alias("orders"))
        .sort("week")
    )
```

## Complexity

O(n) to parse and group, O(w log w) to sort w weeks.

## Another way

Keep the full frame with `with_columns`, then `filter(pl.col("week").is_not_null())` before the `group_by`. Or count bad dates separately with `null_count()` to report them, which is what a careful pipeline does.
