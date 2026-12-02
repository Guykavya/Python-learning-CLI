import numpy as np


def f_mean(y_train, h, X_tr=None, X_future=None):
    return np.zeros(h)


def f_naive(y_train, h, X_tr=None, X_future=None):
    return np.zeros(h)


def f_snaive(y_train, h, X_tr=None, X_future=None, m=7):
    return np.zeros(h)


def f_drift(y_train, h, X_tr=None, X_future=None):
    return np.zeros(h)


def f_savg(y_train, h, X_tr=None, X_future=None, m=7, weeks=4):
    return np.zeros(h)


def f_snaive_drift(y_train, h, X_tr=None, X_future=None, m=7):
    return np.zeros(h)
