import os

# Set before NumPy is imported (track note M2): OpenBLAS sizes its buffers by thread count.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import math

import numpy as np


def softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def cross_entropy_with_logits(z, y):
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return float(-np.mean(log_p[np.arange(len(y)), y]))


class MLP:
    """The chapter's MLP (section 6.4): tanh hidden layers, raw logits out, He initialisation."""

    def __init__(self, sizes, seed=0):
        r = np.random.default_rng(seed)
        self.W, self.b = [], []
        for fan_in, fan_out in zip(sizes[:-1], sizes[1:]):
            self.W.append(r.normal(0, math.sqrt(2 / fan_in), (fan_in, fan_out)))
            self.b.append(np.zeros(fan_out))

    def params(self):
        return [p for pair in zip(self.W, self.b) for p in pair]          # W0, b0, W1, b1, ...

    def forward(self, X):
        self.A, self.Z = [X], []
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            Z = self.A[-1] @ W + b
            self.Z.append(Z)
            self.A.append(Z if i == len(self.W) - 1 else np.tanh(Z))
        return self.A[-1]

    def loss(self, X, y):
        return cross_entropy_with_logits(self.forward(X), y)

    def loss_and_grads(self, X, y):
        logits = self.forward(X)
        loss = cross_entropy_with_logits(logits, y)
        dZ = (softmax(logits) - np.eye(logits.shape[1])[y]) / len(y)
        grads = []
        for i in reversed(range(len(self.W))):
            grads += [dZ.sum(0), self.A[i].T @ dZ]
            if i > 0:
                dZ = (dZ @ self.W[i].T) * (1 - np.tanh(self.Z[i - 1]) ** 2)
        grads.reverse()
        return loss, grads

    def predict(self, X):
        return self.forward(X).argmax(1)


class Spy:
    """Wraps a network and records every mini-batch the training loop sends to loss_and_grads."""

    def __init__(self, net):
        self.net, self.batches = net, []

    def params(self):
        return self.net.params()

    def forward(self, X):
        return self.net.forward(X)

    def loss(self, X, y):
        return self.net.loss(X, y)

    def predict(self, X):
        return self.net.predict(X)

    def loss_and_grads(self, X, y):
        self.batches.append(np.array(X, copy=True))
        return self.net.loss_and_grads(X, y)
