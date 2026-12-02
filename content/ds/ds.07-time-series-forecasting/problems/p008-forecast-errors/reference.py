import numpy as np


def _pair(y_true, y_pred):
    a, f = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    if a.shape != f.shape:
        raise ValueError("y_true and y_pred must have the same length")
    return a, f


def mae(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.mean(np.abs(a - f)))


def rmse(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.sqrt(np.mean((a - f) ** 2)))


def mape(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    if np.any(a == 0):
        raise ValueError("MAPE is undefined when an actual value is 0")
    return float(np.mean(np.abs(a - f) / np.abs(a)))


def smape(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    denom = np.abs(a) + np.abs(f)
    terms = np.where(denom == 0, 0.0, 2 * np.abs(a - f) / np.where(denom == 0, 1.0, denom))
    return float(np.mean(terms))


def bias(y_true, y_pred):
    a, f = _pair(y_true, y_pred)
    return float(np.mean(f - a))
