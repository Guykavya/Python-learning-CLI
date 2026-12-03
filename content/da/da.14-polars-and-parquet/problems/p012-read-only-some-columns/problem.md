# Read only some columns

Chapter sections 8 and 9. Parquet stores each column in its own chunk, so reading **only the columns you need** skips the bytes of all the others. `pl.read_parquet(path, columns=[...])` does that.

Write `read_columns(path, columns)`. It returns a DataFrame with **only** the columns in the list `columns`, **in the order asked**. If any name in `columns` is not in the file, raise `ValueError` whose message contains the missing name (Polars raises its own `ColumnNotFoundError`; translate it). A missing name must not produce a partial result.

## Example

```python
# file has the columns id, country, total, note
read_columns(path, ["total", "id"]).columns      # ['total', 'id']
read_columns(path, ["total", "oops"])            # ValueError: ... oops ...
```
