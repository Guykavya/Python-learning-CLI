## Approach

If the remainder is small next to the component, `Var(R)/Var(C + R)` is small and the strength is close to 1. The `max(0, …)` handles the case in which the
remainder is *larger* than the combined signal, which a strength cannot express.

## Code

```python
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose


def strength(component, remainder):
    c, r = np.asarray(component, float), np.asarray(remainder, float)
    total = np.var(c + r)
    if total == 0:
        return 0.0
    return float(max(0.0, 1 - np.var(r) / total))


def seasonal_strength(y, m):
    dec = seasonal_decompose(y, model="additive", period=m)
    seasonal, resid = np.asarray(dec.seasonal, float), np.asarray(dec.resid, float)
    ok = ~np.isnan(resid)
    return strength(seasonal[ok], resid[ok])
```

## Cost

One decomposition.

## Another way

Hyndman's book defines the trend strength the same way with the trend as component. A strong seasonality tells you that a **seasonal** baseline will be
hard to beat; a strong trend tells you a pure seasonal baseline needs a trend correction (chapter section 2.4).
