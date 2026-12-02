## Approach

The direct strategy answers "what will happen `k` days from now **given what I know now**" with a dedicated model for each `k`. There is no feeding back of predictions, so errors do not compound; the cost is `h`
models and a training table per horizon.

## Code

```python
import numpy as np


def direct_forecast(y_train, h, make_model, n_lags=7):
    y = np.asarray(y_train, dtype=float)
    n = len(y)
    out = []
    last = y[n - n_lags:][None, :]
    for k in range(1, h + 1):
        ts = np.arange(n_lags - 1, n - k)
        if len(ts) < 2:
            raise ValueError(f"not enough history for horizon {k}")
        X = np.stack([y[t - n_lags + 1:t + 1] for t in ts])
        target = y[ts + k]
        model = make_model().fit(X, target)
        out.append(float(np.ravel(model.predict(last))[0]))
    return np.array(out)
```

## Cost

`h` fits.

## Another way

The chapter trains **one** model for all horizons with `k` as a feature (and the weekday of the target date), on a table of features measured at the origin. It also compares the direct and the **recursive**
strategy (predict one step, feed it back as a lag) and finds no visible compounding on this series, but warns that a small bias in the one-step model grows with the horizon on real data.
