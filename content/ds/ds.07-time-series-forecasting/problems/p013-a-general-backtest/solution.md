## Approach

The only thing a backtest function must guarantee is *what the forecaster is allowed to see*. By building `y_train` and `X_tr` with slices that end at `o` (never beyond) and
passing only the `h` future rows of the known-in-advance covariates, the harness makes it impossible for a well-behaved forecaster to peek.

## Code

```python
import numpy as np
import pandas as pd


def backtest(y, forecaster, h=14, initial=500, step=14, window=None, X=None):
    rows = []
    for o in range(initial, len(y) - h + 1, step):
        lo = 0 if window is None else max(0, o - window)
        y_train = y.iloc[lo:o]
        X_tr = None if X is None else X.iloc[lo:o]
        X_future = None if X is None else X.iloc[o:o + h]
        fc = np.asarray(forecaster(y_train, h, X_tr=X_tr, X_future=X_future), dtype=float)
        if fc.shape != (h,):
            raise ValueError(f"forecaster returned {fc.shape}, expected ({h},)")
        for k in range(h):
            rows.append((y.index[o - 1], y.index[o + k], k + 1, float(y.iloc[o + k]), fc[k]))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])
```

## Cost

`number of origins ×` the cost of one forecast.

## Another way

Backtests of slow models are the expensive part of forecasting work: keep the harness generic (this signature) so the same backtest scores baselines, Holt-Winters, SARIMAX and
machine-learning models on identical origins.
