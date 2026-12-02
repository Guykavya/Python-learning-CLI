## Approach

Momentum keeps a running velocity: a sum of past gradients, each older one weighted by one more factor of `μ`. Along a direction where
the gradient keeps its sign the velocity grows (up to `1/(1−μ)` times the gradient), so progress speeds up; where the gradient flips
sign the terms cancel and the zigzag is damped. The base class handles the in-place update, so the subclass only stores the state and
computes the step.

## Code

```python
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
        self.mu = momentum
        self.v = [np.zeros_like(p, dtype=float) for p in params]

    def _update(self, i, g):
        self.v[i] = self.mu * self.v[i] + g
        return self.lr * self.v[i]
```

## Cost

`O(P)` time per step for `P` parameters, and `O(P)` extra memory for the velocities (Adam needs twice that).

## Another way

The "classic" form stores the step itself: `v = μv − η g; p += v`. With a constant learning rate it gives exactly the same path
(that `v` is `−η` times ours). The two differ only when the learning rate changes during training, because PyTorch's form applies the
new rate to the whole velocity at once.
