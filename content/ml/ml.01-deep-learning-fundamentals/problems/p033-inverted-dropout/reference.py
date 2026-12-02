import numpy as np


class Dropout:
    """Inverted dropout: in training, zero each value with probability p and scale the survivors by 1/(1-p)."""

    def __init__(self, p=0.5, seed=0):
        if not 0 <= p < 1:
            raise ValueError(f"p must be in [0, 1), got {p}")
        self.p, self.rng, self.mask = p, np.random.default_rng(seed), None

    def forward(self, x, train=True):
        if not train or self.p == 0:
            self.mask = None                                # identity: nothing to remember
            return x
        self.mask = (self.rng.random(x.shape) >= self.p) / (1 - self.p)
        return x * self.mask

    def backward(self, dout):
        return dout if self.mask is None else dout * self.mask
