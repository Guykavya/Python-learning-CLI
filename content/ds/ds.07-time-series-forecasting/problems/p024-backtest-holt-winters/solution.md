## Approach

The series is **multiplicative** (the weekend peak is 25% above average whether sales are 200 or 300), so modelling the log with additive components is natural. The damped trend flattens the
extrapolation instead of letting it grow forever, usually more accurate at longer horizons.

## Code

```python
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def f_hw(y_train, h, X_tr=None, X_future=None):
    fit = ExponentialSmoothing(np.log(y_train), trend="add", damped_trend=True, seasonal="add",
                               seasonal_periods=7, initialization_method="estimated").fit()
    return np.exp(np.asarray(fit.forecast(h), dtype=float))
```

## Cost

About 0.12 s per fit on 500 to 700 days (a numerical optimisation of four smoothing parameters).

## Another way

The chapter's full backtest (32 origins, 1,000+ days) gives Holt-Winters an MAE of 22.7 against 31.3 for seasonal naive (skill +0.273, 95% interval [+0.201, +0.342]) and +0.139 against the best simple baseline.
It cannot know about promotions and holidays (section 7.5): SARIMAX with regressors (section 8) and gradient boosting (section 9) can.
