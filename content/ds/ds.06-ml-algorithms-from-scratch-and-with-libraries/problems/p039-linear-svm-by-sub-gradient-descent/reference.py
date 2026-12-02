import numpy as np


def linear_svm_subgradient(X, y, C=1.0, iters=20000):
    X = np.asarray(X, float)
    y = np.where(np.asarray(y) > 0, 1.0, -1.0)
    w, b = np.zeros(X.shape[1]), 0.0
    w_avg, b_avg, count = np.zeros_like(w), 0.0, 0
    for t in range(1, iters + 1):
        viol = y * (X @ w + b) < 1
        gw = w - C * (y[viol, None] * X[viol]).sum(0)
        gb = -C * y[viol].sum()
        step = 1.0 / (t + 100)
        w, b = w - step * gw, b - step * gb * 0.5
        if t > iters // 2:
            count += 1
            w_avg += (w - w_avg) / count
            b_avg += (b - b_avg) / count
    return w_avg, b_avg
