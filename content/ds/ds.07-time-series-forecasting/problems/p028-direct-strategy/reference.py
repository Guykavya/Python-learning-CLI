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
