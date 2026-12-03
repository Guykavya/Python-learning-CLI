## Hint 1

Which method counts nulls for one column? And which expression tells you whether a float is NaN? What does `is_nan` return for a null row, and does `sum` count it?

## Hint 2

```text
nulls = {name: int(df[name].null_count()) for name in df.columns}
nans  = {name: int(df[name].is_nan().sum()) for name in df.columns if df[name].dtype.is_float()}
return {"nulls": nulls, "nans": nans}
```
