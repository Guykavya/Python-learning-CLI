import numpy as np


def init_params(n_in, n_hidden, n_out, seed=0):
    r = np.random.default_rng(seed)
    return {"W1": r.normal(0, np.sqrt(1 / n_in), (n_in, n_hidden)), "b1": np.zeros(n_hidden),
            "W2": r.normal(0, np.sqrt(1 / n_hidden), (n_hidden, n_out)), "b2": np.zeros(n_out)}


def forward(X, params):
    """Return the logits and a cache of what backward needs."""
    z1 = X @ params["W1"] + params["b1"]
    a1 = np.tanh(z1)
    logits = a1 @ params["W2"] + params["b2"]
    return logits, (X, a1)


def cross_entropy(logits, y):
    m = logits.max(axis=1, keepdims=True)
    log_p = logits - m - np.log(np.exp(logits - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


def backward(dlogits, cache, params):
    """dlogits = dL/d(logits) for the MEAN loss (already divided by N). Return a dict of gradients."""
    X, a1 = cache
    dW2 = a1.T @ dlogits
    db2 = dlogits.mean(axis=0)
    dz1 = (dlogits @ params["W2"].T) * (1 - a1 ** 2)
    dW1 = X.T @ dz1
    db1 = dz1.mean(axis=0)
    return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}


def loss_and_grads(X, y, params):
    logits, cache = forward(X, params)
    e = np.exp(logits - logits.max(axis=1, keepdims=True))
    p = e / e.sum(axis=1, keepdims=True)
    dlogits = (p - np.eye(logits.shape[1])[y]) / len(y)
    return cross_entropy(logits, y), backward(dlogits, cache, params)


def train(X, y, params, lr=0.5, steps=200):
    """Plain gradient descent; returns the list of losses."""
    losses = []
    for _ in range(steps):
        loss, grads = loss_and_grads(X, y, params)
        for k in params:
            params[k] -= lr * grads[k]
        losses.append(float(loss))
    return losses
