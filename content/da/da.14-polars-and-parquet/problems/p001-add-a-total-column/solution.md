## Approach

`with_columns` keeps every existing column and appends (or replaces) the ones you give it. The expression `pl.col("price") * pl.col("qty")` multiplies the two columns row by row, and a null on either side gives a null result. `.alias("total")` names it.

## Code

```python
import polars as pl


def add_total(df):
    return df.with_columns((pl.col("price") * pl.col("qty")).alias("total"))
```

## Complexity

O(n) for n rows, one pass over two columns. Only the new column is built; Polars shares the other columns with the input.

## Another way

`df.with_columns(total=pl.col("price") * pl.col("qty"))` uses the keyword form: the keyword is the name. `df.select(pl.all(), total=...)` also works but is longer.
