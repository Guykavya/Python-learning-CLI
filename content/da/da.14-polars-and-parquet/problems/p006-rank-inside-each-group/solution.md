## Approach

`rank(method="min", descending=True)` gives 1 to the largest value, and equal values share the smallest rank of their tie. `.over("country")` runs it separately inside each country and writes the answer back to the original rows, so the row order and count do not change. A null stays null.

## Code

```python
import polars as pl


def rank_in_group(df):
    return df.with_columns(
        pl.col("total").rank(method="min", descending=True).over("country").alias("rank")
    )
```

## Complexity

O(n log n) in the worst case (ranking sorts inside each group).

## Another way

With `method="dense"` the next rank after a tie is 2 (no gaps); with `"ordinal"` every row gets a different rank (ties broken by position); with `"average"` the tied rows share the mean rank as a float. The statement fixes `"min"`.
