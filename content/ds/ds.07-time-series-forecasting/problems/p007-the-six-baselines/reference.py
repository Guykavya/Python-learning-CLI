import numpy as np


def f_mean(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(np.mean(y_train)))


def f_naive(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(np.asarray(y_train)[-1]))


def f_snaive(y_train, h, X_tr=None, X_future=None, m=7):
    last = np.asarray(y_train, dtype=float)[-m:]
    return np.array([last[k % m] for k in range(h)])


def f_drift(y_train, h, X_tr=None, X_future=None):
    y = np.asarray(y_train, dtype=float)
    slope = (y[-1] - y[0]) / (len(y) - 1)
    return y[-1] + slope * np.arange(1, h + 1)


def f_savg(y_train, h, X_tr=None, X_future=None, m=7, weeks=4):
    y = np.asarray(y_train, dtype=float)
    profile = y[-m * weeks:].reshape(weeks, m).mean(axis=0)
    return np.array([profile[k % m] for k in range(h)])


def f_snaive_drift(y_train, h, X_tr=None, X_future=None, m=7):
    y = np.asarray(y_train, dtype=float)
    change = np.mean(y[m:] - y[:-m])
    steps = np.arange(1, h + 1)
    return f_snaive(y_train, h, m=m) + change * ((steps - 1) // m + 1)
