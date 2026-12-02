import numpy as np


class Dropout:
    def __init__(self, p=0.5, seed=0):
        self.p = p
        self.rng = np.random.default_rng(seed)

    def forward(self, x, train=True):
        """Training: zero each value with probability p, scale survivors by 1/(1-p). Evaluation: return x."""
        raise NotImplementedError("write the forward pass")

    def backward(self, dout):
        """Gradient through the SAME mask the last forward used."""
        raise NotImplementedError("write the backward pass")
