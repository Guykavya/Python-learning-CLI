## Hint 1

Which argument of `read_parquet` limits the columns, and does it keep your order? What exception class does Polars raise for an unknown name (look at the error message the first time you try)?

## Hint 2

```text
try:
    return pl.read_parquet(path, columns=columns)
except pl.exceptions.ColumnNotFoundError:
    missing = [c for c in columns if c not in <names of the file>]
    raise ValueError("unknown column(s): " + ", ".join(missing))
```
You can get the names of the file cheaply with `pl.read_parquet_schema(path)`.
