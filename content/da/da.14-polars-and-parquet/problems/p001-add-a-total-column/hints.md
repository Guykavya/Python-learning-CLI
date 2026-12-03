## Hint 1

Which verb adds a column and keeps the others? Which verb would throw the other columns away? And how do you name the new column?

## Hint 2

```text
return df.with_columns( (pl.col("price") * pl.col("qty")).alias("total") )
```
`with_columns` returns a new frame; `df` itself is untouched.
