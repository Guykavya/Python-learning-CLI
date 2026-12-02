## Approach

Subtracting the recent level turns "how high is sales?" (which keeps growing, out of the range a tree has seen) into "how far is this weekday from the recent level?" (which is stable). The level is added back at the end. Working in logs makes
the relative target a **ratio**, which is the natural scale for a multiplicative series.

## Code

```python
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor


def _features(ly, dates, origins, ks):
    O = np.asarray(origins)[:, None]
    K = np.asarray(ks)[None, :]
    T = O + K
    J = np.ceil(K / 7).astype(int)
    lvl = np.array([ly[o - 27:o + 1].mean() for o in np.asarray(origins)])[:, None]
    a = ly[T - 7 * J] - lvl
    b = ly[T - 7 * (J + 1)] - lvl
    X = np.stack([a, b, np.broadcast_to(K, T.shape), dates.dayofweek.to_numpy()[T]], axis=-1).reshape(-1, 4)
    target = (ly[T] - lvl).reshape(-1)
    return X.astype(float), target, np.broadcast_to(lvl, T.shape).reshape(-1)


def f_gbm_relative(y_train, h, X_tr=None, X_future=None):
    n = len(y_train)
    dates = y_train.index.append(pd.date_range(y_train.index[-1] + pd.Timedelta(days=1), periods=h, freq="D"))
    ly = np.r_[np.log(y_train.to_numpy(dtype=float)), np.full(h, np.nan)]
    ks = np.arange(1, h + 1)
    X, target, _ = _features(ly, dates, np.arange(35, n - 1), ks)
    ok = np.isfinite(target)
    model = HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=3, random_state=0).fit(X[ok], target[ok])
    Xo, _, lvl = _features(ly, dates, np.array([n - 1]), ks)
    return np.exp(lvl + model.predict(Xo))
```

## Cost

One boosted model per forecast: about 0.2 s on 400 days and 14 steps.

## Another way

The chapter's direct model (`f_gbm`, section 9.3) adds momentum, a third week, `sin`/`cos` of the day of the year and the promotion and holiday flags, and on its 1,461-day series reaches skill +0.467 against seasonal naive. Its raw-target twin has about 23% higher error
and a negative bias (it under-forecasts growth). The trend can also be removed by differencing, as ARIMA does.
