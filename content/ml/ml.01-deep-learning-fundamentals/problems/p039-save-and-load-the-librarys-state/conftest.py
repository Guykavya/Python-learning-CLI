import os

# Set before NumPy is imported (track note M2): OpenBLAS sizes its buffers by thread count.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")


import math

import numpy as np


class Linear:
    def __init__(self, fan_in, fan_out, rng):
        self.W = rng.normal(0, math.sqrt(2 / fan_in), (fan_in, fan_out))
        self.b = rng.normal(0, 0.1, fan_out)

    def forward(self, x, train=True):
        return x @ self.W + self.b

    def state(self):
        return [self.W, self.b]


class Tanh:
    def forward(self, x, train=True):
        return np.tanh(x)

    def state(self):
        return []


class BatchNorm1d:
    def __init__(self, n):
        self.gamma, self.beta = np.ones(n), np.zeros(n)
        self.running_mean, self.running_var = np.zeros(n), np.ones(n)

    def forward(self, x, train=True):
        if train:
            mu, var = x.mean(0), x.var(0)
            self.running_mean = 0.9 * self.running_mean + 0.1 * mu        # rebinds: the next load must still work
            self.running_var = 0.9 * self.running_var + 0.1 * var * len(x) / (len(x) - 1)
        else:
            mu, var = self.running_mean, self.running_var
        return self.gamma * (x - mu) / np.sqrt(var + 1e-5) + self.beta

    def state(self):
        return [self.gamma, self.beta, self.running_mean, self.running_var]


class Sequential:
    def __init__(self, *layers):
        self.layers = list(layers)

    def forward(self, x, train=True):
        for layer in self.layers:
            x = layer.forward(x, train)
        return x

    def predict(self, X):
        return self.forward(X, train=False).argmax(1)


def build(seed, hidden=8):
    rng = np.random.default_rng(seed)
    return Sequential(Linear(6, hidden, rng), BatchNorm1d(hidden), Tanh(), Linear(hidden, 3, rng))


def warm_up(net, seed):
    """Run a few training-mode passes so the batch-norm running statistics are not at their defaults."""
    rng = np.random.default_rng(seed)
    for _ in range(5):
        net.forward(rng.normal(2.0, 3.0, (16, 6)), train=True)
    net.layers[1].gamma[:] = rng.normal(1.0, 0.3, len(net.layers[1].gamma))
    net.layers[1].beta[:] = rng.normal(0.0, 0.3, len(net.layers[1].beta))
