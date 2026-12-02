import numpy as np
from sklearn.metrics import make_scorer


def within_10pct(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs(y_pred - y_true) <= 0.10 * np.abs(y_true)))


def within_10pct_scorer():
    return make_scorer(within_10pct, greater_is_better=True)
