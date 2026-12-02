## Approach

Level, trend and seasonal values are three small exponential smoothers that pass information to each other: the level is smoothed on the **deseasonalised** value, the trend on the change of the level, the seasonal
value on the **de-levelled** value. Writing the recursion yourself shows why `α` is a memory length for the level and why the seasonal states change slowly (`γ` is small in the chapter's fit).

## Code

```python
import numpy as np


def holt_winters_additive(y, alpha, beta, gamma, m, level0, trend0, season0, h):
    y = np.asarray(y, dtype=float)
    level, trend, season = float(level0), float(trend0), [float(v) for v in season0]
    fitted = []
    for t, v in enumerate(y):
        s = season[t % m]
        fitted.append(level + trend + s)
        new_level = alpha * (v - s) + (1 - alpha) * (level + trend)
        new_trend = beta * (new_level - level) + (1 - beta) * trend
        season[t % m] = gamma * (v - level - trend) + (1 - gamma) * s
        level, trend = new_level, new_trend
    n = len(y)
    forecast = np.array([level + (k + 1) * trend + season[(n + k) % m] for k in range(h)])
    return np.array(fitted), forecast
```

## Cost

`O(n + h)`.

## Another way

The chapter fits `ExponentialSmoothing(np.log(y), trend="add", damped_trend=True, seasonal="add", seasonal_periods=7, initialization_method="estimated")`: the same recursions on the log scale (so a
multiplicative series becomes additive), a damped trend and parameters and initial states chosen by maximising the fit. Here everything is given, so the result is deterministic.
