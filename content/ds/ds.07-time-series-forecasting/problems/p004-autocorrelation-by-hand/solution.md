## Approach

Each lag compares the series with a shifted copy of itself. One common denominator (the total variation) keeps `|acf| ≤ 1` and makes the values for
different lags comparable.

## Code

```python
import numpy as np


def acf(y, nlags):
    y = np.asarray(y, dtype=float)
    d = y - y.mean()
    denom = np.sum(d ** 2)
    out = np.empty(nlags + 1)
    for k in range(nlags + 1):
        out[k] = np.sum(d[k:] * d[: len(d) - k]) / denom
    return out
```

## Cost

`O(n · nlags)`; `statsmodels` uses an FFT for `O(n log n)`.

## Another way

`pd.Series(y).autocorr(lag=k)` computes a slightly different number (it correlates the two overlapping slices with their own means). Both are called
"autocorrelation"; always check which convention a function uses.
