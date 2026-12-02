## Approach

On the truncated series the future of row `t` simply does not exist. A feature that needs it either becomes `NaN` or changes value (`shift(-1)`, a centred window, a mean over the
whole series). A feature that only used the past is **identical** in both tables. The test therefore needs no knowledge of how the feature is built.

## Code

```python
import numpy as np
import pandas as pd


def assert_no_lookahead(make_features, series, cuts=(300, 500, 700), tol=1e-9):
    full = make_features(series)
    for t in cuts:
        part = make_features(series.iloc[: t + 1])
        a = full.iloc[t].to_numpy(dtype=float)
        b = part.iloc[t].to_numpy(dtype=float)
        differs = ~np.isclose(a, b, atol=tol, equal_nan=True)
        if differs.any():
            cols = [c for c, bad in zip(part.columns, differs) if bad]
            raise AssertionError(f"look-ahead at cut {t}: {cols}")
    return None
```

## Cost

One extra feature computation per cut.

## Another way

The same idea in the chapter's project is the **corruption test**: replace the data after a date with garbage and check that forecasts made before that date do not change. It catches leaks
inside a *model* (for example a scaler fitted on the whole series), not only inside a feature table.
