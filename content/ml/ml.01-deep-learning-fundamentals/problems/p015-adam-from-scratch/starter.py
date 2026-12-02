import numpy as np


class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        self.params, self.lr, self.t = params, lr, 0
        self.b1, self.b2 = betas
        self.eps, self.wd = eps, weight_decay
        # TODO: one m and one v per parameter array, starting at zero

    def step(self, grads):
        # TODO: count the step, update m and v, correct the bias, change each array in place
        raise NotImplementedError("write Adam.step")
