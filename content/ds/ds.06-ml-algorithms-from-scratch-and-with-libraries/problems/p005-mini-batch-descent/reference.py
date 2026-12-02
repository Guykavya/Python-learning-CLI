import numpy as np


def linreg_minibatch(X, y, lr=0.05, epochs=50, batch=32, seed=0):
    r = np.random.default_rng(seed)
    X, y = np.asarray(X, float), np.asarray(y, float)
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(Xt.shape[1])
    for epoch in range(epochs):
        order = r.permutation(len(y))
        step = lr / (1 + 0.1 * epoch)
        for start in range(0, len(y), batch):
            idx = order[start:start + batch]
            grad = 2 / len(idx) * Xt[idx].T @ (Xt[idx] @ theta - y[idx])
            theta -= step * grad
    return theta
