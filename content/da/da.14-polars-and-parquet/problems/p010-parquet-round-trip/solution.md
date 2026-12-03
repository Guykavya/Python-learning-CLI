## Approach

Write, then read. Parquet keeps the schema, so `Date`, `Int64`, `String` and `Float64` come back unchanged, and nulls stay nulls (a validity mask per column).

## Code

```python
import polars as pl


def roundtrip(df, path):
    df.write_parquet(path)
    return pl.read_parquet(path)
```

## Complexity

O(n) to write and to read. The file is compressed by default, so it is also smaller than the same data as CSV.

## Another way

`pl.scan_parquet(path).collect()` reads through the lazy API and gives the same frame. Going through a CSV instead (`write_csv`, `read_csv`) would lose the types: dates come back as text unless you ask for `try_parse_dates=True`.
