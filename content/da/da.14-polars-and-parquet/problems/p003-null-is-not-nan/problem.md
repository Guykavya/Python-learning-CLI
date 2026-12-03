# Null is not NaN

Chapter section 6. In Polars `null` means "no value" and exists for every type. `NaN` is an actual float value ("not a number") and exists only in float columns. They are counted in different ways: `null_count()` does **not** count NaN.

Write `null_report(df)` that returns a dict with two keys:

- `"nulls"`: a dict `{column name: number of nulls}` for **every** column;
- `"nans"`: a dict `{column name: number of NaN values}` for the **float columns only** (columns of any other type are not listed).

All counts are plain Python `int`.

## Example

```python
df = pl.DataFrame({"id": [1, None, 3],
                   "score": [1.0, float("nan"), None]})
null_report(df)
# {'nulls': {'id': 1, 'score': 1}, 'nans': {'score': 1}}
```
