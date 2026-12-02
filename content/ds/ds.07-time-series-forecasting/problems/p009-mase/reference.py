import numpy as np


def mase(y_true, y_pred, y_train, m=7):
    y = np.asarray(y_train, dtype=float)
    if len(y) <= m:
        raise ValueError("y_train must be longer than the season")
    scale = np.mean(np.abs(y[m:] - y[:-m]))
    if scale == 0:
        raise ValueError("the in-sample seasonal-naive error is 0: MASE is undefined")
    mae = np.mean(np.abs(np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)))
    return float(mae / scale)
