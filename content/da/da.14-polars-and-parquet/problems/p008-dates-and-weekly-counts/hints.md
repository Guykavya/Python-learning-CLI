## Hint 1

What happens to `"2026-02-30"` or `"oops"` if the conversion is strict? Which setting turns them into nulls instead, and what must you do with those nulls before grouping?

## Hint 2

```text
week = pl.col("ordered").str.to_date("%Y-%m-%d", strict=False).dt.truncate("1w")
df.select(week.alias("week"))
  .drop_nulls()
  .group_by("week").agg(pl.len().alias("orders"))
  .sort("week")
```
