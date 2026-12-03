# pandas and back

Chapter section 10.3. Polars and pandas disagree about missing values and about dates. After `df.to_pandas()` and `pl.from_pandas(...)` some columns come back with a **different type**. Knowing which ones is the whole lesson of this problem.

Write `via_pandas(df)` that returns a tuple `(back, changed)`:

- `back` is `pl.from_pandas(df.to_pandas())`, the frame after the round trip;
- `changed` is the **list of column names whose Polars dtype is different in `back`**, in the column order of `df`.

Do not hard-code the names: compare the two schemas.

The rules you should see in the tests: an `Int64` column **with no null** stays `Int64`; an `Int64` column **with a null** comes back `Float64`; a `Float64` column keeps its null as a **null** (not `NaN`); a `Date` column comes back as a `Datetime`; `String` and `Boolean` columns without nulls are unchanged.

## Example

```python
df = pl.DataFrame({"a": [1, 2], "b": [1, None]})
back, changed = via_pandas(df)
back.schema     # Schema({'a': Int64, 'b': Float64})
changed         # ['b']
```
