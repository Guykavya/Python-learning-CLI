import numpy as np


def linreg_minibatch(X, y, lr=0.05, epochs=50, batch=32, seed=0):
    Xt = np.column_stack([np.ones(len(X)), X])
    return np.zeros(Xt.shape[1])
