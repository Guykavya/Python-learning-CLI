## Approach

The moving average over exactly one season cancels the seasonal pattern (every position appears once), so what is left is the slow trend. Subtracting
it leaves seasonality plus noise; averaging by position removes most of the noise and gives the pattern.

## Code

```python
import numpy as np
import pandas as pd


def decompose(y, m):
    y = np.asarray(y, dtype=float)
    n = len(y)
    if m % 2 == 1:
        trend = pd.Series(y).rolling(m, center=True).mean().to_numpy()
    else:
        w = np.r_[0.5, np.ones(m - 1), 0.5] / m
        trend = pd.Series(y).rolling(m + 1, center=True).apply(lambda v: v @ w, raw=True).to_numpy()
    detrended = y - trend
    pattern = np.array([np.nanmean(detrended[i::m]) for i in range(m)])
    pattern = pattern - pattern.mean()
    seasonal = pattern[np.arange(n) % m]
    return trend, seasonal, y - trend - seasonal
```

## Cost

`O(n·m)` for the weighted window, `O(n)` for the rest.

## Another way

STL (`statsmodels.tsa.seasonal.STL`) estimates the trend with local regression and lets the seasonal pattern change slowly; it is more robust to
outliers. For a **multiplicative** series, decompose `log(y)` (chapter section 2.2).
