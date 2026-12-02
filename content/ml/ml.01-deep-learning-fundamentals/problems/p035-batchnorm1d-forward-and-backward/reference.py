import numpy as np


class BatchNorm1d:
    def __init__(self, n, momentum=0.1, eps=1e-5):
        self.gamma, self.beta = np.ones(n), np.zeros(n)
        self.dgamma, self.dbeta = np.zeros(n), np.zeros(n)
        self.running_mean, self.running_var = np.zeros(n), np.ones(n)
        self.momentum, self.eps = momentum, eps

    def forward(self, x, train=True):
        if train:
            n = len(x)
            if n < 2:
                raise ValueError("batch norm needs at least 2 examples per batch in training mode")
            mu, var = x.mean(0), x.var(0)                        # biased variance for normalising
            self.inv_std = 1 / np.sqrt(var + self.eps)
            self.xhat = (x - mu) * self.inv_std
            self.running_mean = (1 - self.momentum) * self.running_mean + self.momentum * mu
            self.running_var = (1 - self.momentum) * self.running_var + self.momentum * var * n / (n - 1)   # unbiased
        else:
            self.xhat = (x - self.running_mean) / np.sqrt(self.running_var + self.eps)
        return self.gamma * self.xhat + self.beta

    def backward(self, dout):
        n = len(dout)
        self.dgamma = (dout * self.xhat).sum(0)
        self.dbeta = dout.sum(0)
        dxhat = dout * self.gamma
        return self.inv_std / n * (n * dxhat - dxhat.sum(0) - self.xhat * (dxhat * self.xhat).sum(0))

    def params(self):
        return [self.gamma, self.beta]

    def grads(self):
        return [self.dgamma, self.dbeta]
