## Approach

Fit every candidate and keep the lowest AIC. `min` over a dict keeps the first of equal values, which gives the "first in the list" tie rule.

## Code

```python
from statsmodels.tsa.arima.model import ARIMA


def best_order(y, candidates):
    if not candidates:
        raise ValueError("no candidate orders")
    if len({d for _, d, _ in candidates}) != 1:
        raise ValueError("AIC is only comparable between models with the same differencing d")
    aics = {tuple(o): float(ARIMA(y, order=tuple(o), trend="n").fit().aic) for o in candidates}
    best = min(aics, key=aics.get)
    return best, aics
```

## Cost

One ARIMA fit per candidate (about 0.05 to 0.2 s each here).

## Another way

AIC is a **screen**, not a verdict (chapter section 8.4): differences below about 2 are noise, it says nothing about whether the model is adequate (check the residuals with the Ljung-Box test), and a
model with a slightly lower AIC but a worse backtest is the worse model. On AR(2) data of 500 values AIC picks `p = 3` now and then by chance; the three seeds of the tests are fixed.
