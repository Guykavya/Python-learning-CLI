"""A small neural-network library in NumPy: layers, a loss, two optimisers and a training loop."""
import math

import numpy as np


# ---------------- layers: forward(x, train) / backward(dout) / params() / grads() ----------------
class Linear:
    def __init__(self, fan_in, fan_out, init="he", rng=None):
        rng = rng if rng is not None else np.random.default_rng(0)
        std = {"he": math.sqrt(2 / fan_in), "xavier": math.sqrt(2 / (fan_in + fan_out)), "small": 0.01}[init]
        self.W, self.b = rng.normal(0, std, (fan_in, fan_out)), np.zeros(fan_out)
        self.dW, self.db = np.zeros_like(self.W), np.zeros_like(self.b)

    def forward(self, x, train=True):
        self.x = x
        return x @ self.W + self.b

    def backward(self, dout):
        self.dW, self.db = self.x.T @ dout, dout.sum(0)
        return dout @ self.W.T

    def params(self):
        return [self.W, self.b]

    def grads(self):
        return [self.dW, self.db]


class ReLU:
    def forward(self, x, train=True):
        self.x = x
        return np.maximum(x, 0.0)

    def backward(self, dout):
        return dout * (self.x > 0)

    def params(self):
        return []

    def grads(self):
        return []


class Tanh:
    def forward(self, x, train=True):
        self.out = np.tanh(x)
        return self.out

    def backward(self, dout):
        return dout * (1 - self.out ** 2)

    def params(self):
        return []

    def grads(self):
        return []


class Dropout:
    def __init__(self, p=0.5, seed=0):
        self.p, self.rng, self.mask = p, np.random.default_rng(seed), None

    def forward(self, x, train=True):
        if not train or self.p == 0:
            self.mask = None
            return x
        self.mask = (self.rng.random(x.shape) >= self.p) / (1 - self.p)
        return x * self.mask

    def backward(self, dout):
        return dout if self.mask is None else dout * self.mask

    def params(self):
        return []

    def grads(self):
        return []


class BatchNorm1d:
    def __init__(self, n, momentum=0.1, eps=1e-5):
        self.gamma, self.beta = np.ones(n), np.zeros(n)
        self.dgamma, self.dbeta = np.zeros(n), np.zeros(n)
        self.running_mean, self.running_var = np.zeros(n), np.ones(n)
        self.momentum, self.eps = momentum, eps

    def forward(self, x, train=True):
        if train:
            n = len(x)
            mu, var = x.mean(0), x.var(0)
            self.inv_std = 1 / np.sqrt(var + self.eps)
            self.xhat = (x - mu) * self.inv_std
            self.running_mean = (1 - self.momentum) * self.running_mean + self.momentum * mu
            self.running_var = (1 - self.momentum) * self.running_var + self.momentum * var * n / max(n - 1, 1)
        else:
            self.xhat = (x - self.running_mean) / np.sqrt(self.running_var + self.eps)
        return self.gamma * self.xhat + self.beta

    def backward(self, dout):
        n = len(dout)
        self.dgamma, self.dbeta = (dout * self.xhat).sum(0), dout.sum(0)
        dxhat = dout * self.gamma
        return self.inv_std / n * (n * dxhat - dxhat.sum(0) - self.xhat * (dxhat * self.xhat).sum(0))

    def params(self):
        return [self.gamma, self.beta]

    def grads(self):
        return [self.dgamma, self.dbeta]


class Sequential:
    def __init__(self, *layers):
        self.layers = list(layers)

    def forward(self, x, train=True):
        for layer in self.layers:
            x = layer.forward(x, train)
        return x

    def backward(self, dout):
        for layer in reversed(self.layers):
            dout = layer.backward(dout)
        return dout

    def params(self):
        return [p for layer in self.layers for p in layer.params()]

    def grads(self):
        return [g for layer in self.layers for g in layer.grads()]

    def predict(self, X):
        return self.forward(X, train=False).argmax(1)


# ---------------- loss ----------------
class SoftmaxCrossEntropy:
    def __call__(self, logits, y):
        n = len(y)
        m = logits.max(axis=1, keepdims=True)
        log_p = logits - m - np.log(np.exp(logits - m).sum(axis=1, keepdims=True))
        d = np.exp(log_p)
        d[np.arange(n), y] -= 1
        return float(-np.mean(log_p[np.arange(n), y])), d / n


# ---------------- optimisers: step(grads) updates the parameter arrays in place ----------------
class SGD:
    def __init__(self, params, lr=0.01, momentum=0.0, weight_decay=0.0):
        self.params, self.lr, self.mu, self.wd = params, lr, momentum, weight_decay
        self.v = [np.zeros_like(p) for p in params]

    def step(self, grads):
        for i, (p, g) in enumerate(zip(self.params, grads)):
            self.v[i] = self.mu * self.v[i] + g
            p -= self.lr * self.v[i]
            if self.wd and p.ndim >= 2:
                p -= self.lr * self.wd * p


class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        self.params, self.lr, self.eps, self.wd = params, lr, eps, weight_decay
        self.b1, self.b2, self.t = betas[0], betas[1], 0
        self.m = [np.zeros_like(p) for p in params]
        self.v = [np.zeros_like(p) for p in params]

    def step(self, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g ** 2
            m_hat = self.m[i] / (1 - self.b1 ** self.t)
            v_hat = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
            if self.wd and p.ndim >= 2:
                p -= self.lr * self.wd * p


# ---------------- training ----------------
def train(model, loss_fn, opt, X, y, epochs=20, batch_size=32, seed=0, X_val=None, y_val=None):
    rng = np.random.default_rng(seed)
    history = {"train_loss": [], "val_loss": [], "val_acc": []}
    for _ in range(epochs):
        order = rng.permutation(len(y))
        total = 0.0
        for start in range(0, len(y), batch_size):
            idx = order[start:start + batch_size]
            loss, dlogits = loss_fn(model.forward(X[idx], train=True), y[idx])
            model.backward(dlogits)
            opt.step(model.grads())
            total += loss * len(idx)
        history["train_loss"].append(total / len(y))
        if X_val is not None:
            out = model.forward(X_val, train=False)
            history["val_loss"].append(loss_fn(out, y_val)[0])
            history["val_acc"].append(float(np.mean(out.argmax(1) == y_val)))
    return history
