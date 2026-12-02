import numpy as np


def add_ones(X):
    X = np.asarray(X, dtype=float)
    return np.column_stack([np.ones(len(X)), X])


def linreg_closed(X, y):
    theta = np.linalg.lstsq(add_ones(X), np.asarray(y, dtype=float), rcond=None)[0]
    return float(theta[0]), theta[1:]
