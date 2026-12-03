## Hint 1

Which method gives the rank of a value in a column, and how do you say "largest first" and "ties share the lowest rank"? Then: how do you ask for the rank inside each country and still keep every row?

## Hint 2

```text
pl.col("total").rank(method="min", descending=True).over("country").alias("rank")
```
Put that expression inside `with_columns`. No `sort`, no `group_by`.
