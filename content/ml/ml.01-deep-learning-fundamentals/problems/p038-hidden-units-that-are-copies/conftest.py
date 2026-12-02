import os

# Set before NumPy is imported (track note M2): OpenBLAS sizes its buffers by thread count.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")


import math

import numpy as np


def two_circles(n, seed):
    """Inner circle (radius 1) = class 0, outer ring (radius 2) = class 1, in random order. Not linearly separable."""
    r = np.random.default_rng(seed)
    y = r.integers(0, 2, n)
    angle = r.uniform(0, 2 * math.pi, n)
    radius = 1.0 + y + r.normal(0, 0.15, n)
    X = np.column_stack([radius * np.cos(angle), radius * np.sin(angle)])
    return X, y


def _softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def _cross_entropy(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return float(-np.mean(log_p[np.arange(len(y)), y]))


ACTS = {
    "tanh": (np.tanh, lambda z: 1 - np.tanh(z) ** 2),
    "relu": (lambda z: np.maximum(z, 0.0), lambda z: (z > 0).astype(float)),
    "identity": (lambda z: z, lambda z: np.ones_like(z)),
}


class MLP:
    """The chapter's MLP (section 6.4). act: tanh, relu or identity; init: xavier, he, zero or const (every weight 0.1)."""

    def __init__(self, sizes, act="tanh", init="xavier", seed=0):
        self.act = act
        r = np.random.default_rng(seed)
        self.W, self.b = [], []
        for fan_in, fan_out in zip(sizes[:-1], sizes[1:]):
            std = {"xavier": math.sqrt(2 / (fan_in + fan_out)), "he": math.sqrt(2 / fan_in), "zero": 0.0, "const": 0.0}[init]
            self.W.append(np.full((fan_in, fan_out), 0.1) if init == "const" else r.normal(0, std, (fan_in, fan_out)))
            self.b.append(np.zeros(fan_out))

    def params(self):
        return [p for pair in zip(self.W, self.b) for p in pair]          # W0, b0, W1, b1, ...

    def forward(self, X):
        f = ACTS[self.act][0]
        self.A, self.Z = [X], []
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            Z = self.A[-1] @ W + b
            self.Z.append(Z)
            self.A.append(Z if i == len(self.W) - 1 else f(Z))
        return self.A[-1]

    def loss(self, X, y):
        return _cross_entropy(self.forward(X), y)

    def loss_and_grads(self, X, y):
        df = ACTS[self.act][1]
        logits = self.forward(X)
        loss = _cross_entropy(logits, y)
        dZ = (_softmax(logits) - np.eye(logits.shape[1])[y]) / len(y)
        grads = []
        for i in reversed(range(len(self.W))):
            grads += [dZ.sum(0), self.A[i].T @ dZ]
            if i > 0:
                dZ = (dZ @ self.W[i].T) * df(self.Z[i - 1])
        grads.reverse()
        return loss, grads

    def predict(self, X):
        return self.forward(X).argmax(1)
