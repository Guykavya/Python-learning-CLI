import numpy as np


def linreg_gd(X, y, lr=0.1, epochs=10000, tol=1e-10):
    X, y = np.asarray(X, float), np.asarray(y, float)
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(Xt.shape[1])
    for epoch in range(epochs):
        theta -= lr * 2 / len(y) * Xt.T @ (Xt @ theta - y)      # raw columns: diverges or crawls
    return theta[0], theta[1:], epochs
