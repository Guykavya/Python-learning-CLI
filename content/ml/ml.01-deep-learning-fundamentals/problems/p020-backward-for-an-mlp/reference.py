import math

import numpy as np


def relu(z):
    return np.maximum(z, 0.0)


def d_relu(z):
    return (z > 0).astype(float)


def d_tanh(z):
    return 1 - np.tanh(z) ** 2


ACTS = {"relu": (relu, d_relu), "tanh": (np.tanh, d_tanh)}


def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def cross_entropy_with_logits(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return -np.mean(log_p[np.arange(len(y)), y])


class MLP:
    def __init__(self, sizes, act="relu", init="he", seed=0):
        self.sizes, self.act = sizes, act
        r = np.random.default_rng(seed)
        self.W, self.b = [], []
        for fan_in, fan_out in zip(sizes[:-1], sizes[1:]):
            std = {"he": math.sqrt(2 / fan_in), "xavier": math.sqrt(2 / (fan_in + fan_out))}[init]
            self.W.append(r.normal(0, std, (fan_in, fan_out)))
            self.b.append(np.zeros(fan_out))

    def params(self):
        return [p for pair in zip(self.W, self.b) for p in pair]            # W0, b0, W1, b1, ...

    def forward(self, X):
        f = ACTS[self.act][0]
        self.A, self.Z = [X], []
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            Z = self.A[-1] @ W + b
            self.Z.append(Z)
            self.A.append(Z if i == len(self.W) - 1 else f(Z))              # the last layer outputs raw logits
        return self.A[-1]

    def backward(self, dlogits):
        df = ACTS[self.act][1]
        grads = []
        dZ = dlogits
        for i in reversed(range(len(self.W))):
            grads += [dZ.sum(0), self.A[i].T @ dZ]                          # (db, dW), appended in reverse
            if i > 0:
                dZ = (dZ @ self.W[i].T) * df(self.Z[i - 1])
        grads.reverse()
        return grads

    def loss_and_grads(self, X, y):
        logits = self.forward(X)
        loss = cross_entropy_with_logits(logits, y)
        dlogits = (softmax(logits) - np.eye(logits.shape[1])[y]) / len(y)
        return loss, self.backward(dlogits)
