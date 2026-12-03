## Approach

Do the round trip and compare the schemas column by column. What the comparison shows:

| Polars column | after pandas and back | why |
|---|---|---|
| `Int64`, no null | `Int64` | pandas has `int64` |
| `Int64` with a null | `Float64` | pandas turns the null into `NaN`, so the column must be float |
| `Float64` with a null | `Float64`, still null | `from_pandas` turns `NaN` back into null |
| `Date` | `Datetime` | default pandas dtypes have no pure date |
| `String`, `Boolean` (no nulls) | unchanged | |

## Code

```python
import polars as pl


def via_pandas(df):
    back = pl.from_pandas(df.to_pandas())
    changed = [name for name in df.columns if df.schema[name] != back.schema[name]]
    return back, changed
```

## Complexity

O(n * c): the data is copied once each way (Polars to pandas needs pyarrow or numpy conversion).

## Another way

`df.to_pandas(use_pyarrow_extension_array=True)` keeps the Arrow types (`int64[pyarrow]`, `date32`) and a real missing marker, so `changed` would be empty. The cheapest rule is still: stay in Polars and convert only the small table a plot or model needs.
