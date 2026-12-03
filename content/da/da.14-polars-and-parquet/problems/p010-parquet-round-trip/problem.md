# Parquet round trip

Chapter sections 8 and 9. A Parquet file stores the **type** of every column, so a column comes back as the same type, nulls included. (A CSV forgets all types.)

Write `roundtrip(df, path)`. `path` is a `pathlib.Path` ending in `.parquet` in an existing folder. Write `df` to that file as Parquet, then **read the file back** and return the new frame. Do not return the input frame itself: the point is what comes out of the file.

## Example

```python
import datetime as dt
import polars as pl

df = pl.DataFrame({"day": [dt.date(2026, 1, 5), None], "qty": [3, None]})
back = roundtrip(df, tmp_path / "x.parquet")
back.schema    # Schema({'day': Date, 'qty': Int64})
back.to_dicts()   # [{'day': datetime.date(2026, 1, 5), 'qty': 3}, {'day': None, 'qty': None}]
```
