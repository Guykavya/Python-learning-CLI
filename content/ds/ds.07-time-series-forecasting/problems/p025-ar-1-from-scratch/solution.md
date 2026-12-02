## Approach

The model is a regression of the series on its own past. Substituting the long-run mean `μ` gives `y_t − μ = φ (y_{t−1} − μ) + ε`: the deviation from the mean is multiplied by `φ` at every step, so the forecast
decays geometrically towards `μ`. The chapter's `SARIMAX(order=(1,0,0))` finds `0.669` against the true `0.700` on 2,000 values, within its standard error of `0.017`.

## Code

```python
import numpy as np


def fit_ar1(y):
    y = np.asarray(y, dtype=float)
    X = np.column_stack([np.ones(len(y) - 1), y[:-1]])
    c, phi = np.linalg.lstsq(X, y[1:], rcond=None)[0]
    return float(c), float(phi)


def forecast_ar1(c, phi, last, h):
    if abs(phi) >= 1:
        raise ValueError("|phi| must be below 1: a non-stationary AR(1) has no long-run mean")
    mean = c / (1 - phi)
    return mean + phi ** np.arange(1, h + 1) * (last - mean)
```

## Cost

`O(n)` for the fit.

## Another way

Maximum likelihood (what `statsmodels` does) and least squares give almost the same `φ` for a long series; they differ slightly in how the first value is treated. For `|φ|` close to 1 the series is nearly a
random walk and the long-run mean becomes unreliable.
