import numpy as np


def mase(y_true, y_pred, y_train, m=7):
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))
