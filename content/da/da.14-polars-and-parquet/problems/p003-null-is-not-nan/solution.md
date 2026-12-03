## Approach

Two different counters for two different ideas. `Series.null_count()` counts nulls and ignores NaN. `Series.is_nan()` gives a boolean Series (null where the value is null), and `.sum()` skips the nulls and adds the Trues. `is_nan` only exists on float columns, so we check the dtype first.

## Code

```python
def null_report(df):
    nulls = {name: int(df[name].null_count()) for name in df.columns}
    nans = {}
    for name in df.columns:
        if df[name].dtype.is_float():
            nans[name] = int(df[name].is_nan().sum())
    return {"nulls": nulls, "nans": nans}
```

## Complexity

O(n * c) for n rows and c columns: one pass per column.

## Another way

`df.null_count().row(0, named=True)` gives all null counts at once. For NaN, `df.select(cs.float().is_nan().sum())` with `import polars.selectors as cs` does it in one call.
