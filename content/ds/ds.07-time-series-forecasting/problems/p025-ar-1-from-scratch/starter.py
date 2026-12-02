import numpy as np


def fit_ar1(y):
    return 0.0, 0.0


def forecast_ar1(c, phi, last, h):
    return np.full(h, float(last))
