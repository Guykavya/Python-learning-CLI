## Approach

`columns=` pushes the selection into the reader, so unused column chunks are never decoded. Polars raises `ColumnNotFoundError` for an unknown name; we catch it and raise `ValueError` that names every missing column. We look at the schema (footer only) to find which names are missing.

## Code

```python
import polars as pl


def read_columns(path, columns):
    try:
        return pl.read_parquet(path, columns=columns)
    except pl.exceptions.ColumnNotFoundError:
        names = pl.read_parquet_schema(path)
        missing = [c for c in columns if c not in names]
        raise ValueError("unknown column(s): " + ", ".join(missing)) from None
```

## Complexity

Cost is proportional to the bytes of the requested columns only, not of the whole file.

## Another way

Check first: `missing = [c for c in columns if c not in pl.read_parquet_schema(path)]` and raise before reading anything. Or use the lazy API: `pl.scan_parquet(path).select(columns).collect()` prunes the same way and raises `ColumnNotFoundError` at `collect`.
