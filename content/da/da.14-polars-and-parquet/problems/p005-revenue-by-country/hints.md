## Hint 1

Which verb makes one row per country? Which expression sums a column and how do you name the result? After the grouping, is the order of the rows guaranteed?

## Hint 2

```text
df.group_by("country").agg(pl.col("total").sum().alias("revenue"))
  .sort(["revenue", "country"], descending=[True, False])
```
`descending` can be a list with one flag per sort column.
