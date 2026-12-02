import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def f_hw(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(y_train.iloc[-1]))
