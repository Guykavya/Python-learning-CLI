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
