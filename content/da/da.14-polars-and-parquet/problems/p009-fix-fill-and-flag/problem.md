# Fix: fill and flag

Chapter sections 6 and 11. A common cleaning step is: **remember which values were missing, then fill them**. The function below is supposed to take a frame with a Float64 column `score` that has nulls and return the frame with

- `score` filled: every null replaced by `0.0`;
- a new last column `was_missing`, a **Boolean** that is `True` exactly on the rows where the **original** `score` was null.

It has **three bugs**. Find and fix all three. The code is also your `solution.py`.

```python
import polars as pl


def fill_and_flag(df):
    out = df.with_columns(pl.col("score").fill_null(0.0))
    out = out.with_columns((pl.col("score") == None).cast(pl.Int8).alias("was_missing"))
    return out
```

## Example

```python
df = pl.DataFrame({"id": [1, 2, 3], "score": [4.0, None, 2.5]})
fill_and_flag(df).to_dict(as_series=False)
# {'id': [1, 2, 3], 'score': [4.0, 0.0, 2.5], 'was_missing': [False, True, False]}
```

All other columns stay as they are, in the same order. The input must not be changed.
