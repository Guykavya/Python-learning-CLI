## Approach

Absolute errors are grouped by the horizon column and averaged; building the DataFrame from a dict of Series aligns them on the horizon index.

## Code

```python
import pandas as pd


def by_horizon(results, names):
    missing = [n for n in names if n not in results]
    if missing:
        raise ValueError(f"unknown model names: {missing}")
    cols = {n: (results[n]["actual"] - results[n]["forecast"]).abs().groupby(results[n]["horizon"]).mean() for n in names}
    return pd.DataFrame(cols)
```

## Cost

`O(rows)` per model.

## Another way

Add the same grouping by **origin** (`groupby("origin")`) to see which forecast dates were hard: the chapter finds that the worst origins are those followed by holidays and promotions the baseline did not know about.
