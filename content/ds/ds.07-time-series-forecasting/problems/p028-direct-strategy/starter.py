import numpy as np


def direct_forecast(y_train, h, make_model, n_lags=7):
    y = np.asarray(y_train, dtype=float)
    return np.full(h, y[-1])
