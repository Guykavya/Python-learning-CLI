import numpy as np


class Optimizer:
    def __init__(self, params, lr):
        self.params, self.lr, self.t = params, lr, 0

    def step(self, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            p -= self._update(i, g)          # in place

    def _update(self, i, g):
        raise NotImplementedError


class SGD(Optimizer):
    def __init__(self, params, lr=0.01, momentum=0.0):
        super().__init__(params, lr)
        # keep the momentum and one velocity array (zeros) per parameter

    def _update(self, i, g):
        """Return the amount to subtract from params[i]: v = momentum * v + g, then lr * v."""
        return np.zeros_like(g)
