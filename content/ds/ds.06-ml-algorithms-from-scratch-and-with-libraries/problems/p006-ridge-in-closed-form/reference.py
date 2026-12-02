import numpy as np


def ridge_closed(X, y, alpha):
    X, y = np.asarray(X, float), np.asarray(y, float)
    xm, ym = X.mean(0), y.mean()
    Xc, yc = X - xm, y - ym
    w = np.linalg.solve(Xc.T @ Xc + alpha * np.eye(X.shape[1]), Xc.T @ yc)
    return float(ym - xm @ w), w
