## Hint 1

Which two calls make the round trip? Once you have `back`, how can you ask "did this column keep its dtype" for every column, without writing each name?

## Hint 2

```text
back = pl.from_pandas(df.to_pandas())
changed = [name for name in df.columns if df.schema[name] != back.schema[name]]
return back, changed
```
Both `schema` objects behave like dicts from column name to dtype.
