"""A small neural-network library in NumPy. Fill in every class; the tests import all of these names."""
import math

import numpy as np


class Linear:
    def __init__(self, fan_in, fan_out, init="he", rng=None):
        raise NotImplementedError("Linear: W (fan_in, fan_out) from rng.normal with the std of `init`, b zeros")

    def forward(self, x, train=True):
        raise NotImplementedError

    def backward(self, dout):
        raise NotImplementedError

    def params(self):
        return []

    def grads(self):
        return []


class ReLU:
    def forward(self, x, train=True):
        raise NotImplementedError

    def backward(self, dout):
        raise NotImplementedError

    def params(self):
        return []

    def grads(self):
        return []


class Tanh(ReLU):
    pass


class Dropout(ReLU):
    def __init__(self, p=0.5, seed=0):
        self.p = p


class BatchNorm1d(ReLU):
    def __init__(self, n, momentum=0.1, eps=1e-5):
        self.n = n


class Sequential:
    def __init__(self, *layers):
        self.layers = list(layers)

    def forward(self, x, train=True):
        raise NotImplementedError

    def backward(self, dout):
        raise NotImplementedError

    def params(self):
        return []

    def grads(self):
        return []

    def predict(self, X):
        raise NotImplementedError


class SoftmaxCrossEntropy:
    def __call__(self, logits, y):
        """Return (mean loss as a float, d loss / d logits)."""
        raise NotImplementedError


class SGD:
    def __init__(self, params, lr=0.01, momentum=0.0, weight_decay=0.0):
        self.params = params

    def step(self, grads):
        raise NotImplementedError


class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        self.params = params

    def step(self, grads):
        raise NotImplementedError


def train(model, loss_fn, opt, X, y, epochs=20, batch_size=32, seed=0, X_val=None, y_val=None):
    """Return {"train_loss": [...], "val_loss": [...], "val_acc": [...]}."""
    raise NotImplementedError
