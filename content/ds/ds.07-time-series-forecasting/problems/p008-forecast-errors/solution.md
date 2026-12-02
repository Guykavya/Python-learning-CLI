## Approach

The summary numbers answer different questions: MAE is the typical miss in the series' own units, RMSE punishes big misses, MAPE and sMAPE are percentages (unstable
near 0), and bias says whether the forecast is systematically high or low.

## Code

```python
import numpy as np


def _pair(y_true, y_pred):
    a, f = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    if a.shape != f.shape:
        raise ValueError("y_true and y_pred must have the same length")
    return a, f


def mae(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.mean(np.abs(a - f)))


def rmse(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.sqrt(np.mean((a - f) ** 2)))


def mape(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    if np.any(a == 0):
        raise ValueError("MAPE is undefined when an actual value is 0")
    return float(np.mean(np.abs(a - f) / np.abs(a)))


def smape(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    denom = np.abs(a) + np.abs(f)
    terms = np.where(denom == 0, 0.0, 2 * np.abs(a - f) / np.where(denom == 0, 1.0, denom))
    return float(np.mean(terms))


def bias(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.mean(f - a))
```

## Cost

`O(n)`.

## Another way

`sklearn.metrics` has `mean_absolute_error`, `root_mean_squared_error` and `mean_absolute_percentage_error`, but its MAPE divides by `max(|y|, eps)` instead of raising, and
sMAPE is not included; writing them yourself makes every convention visible.
