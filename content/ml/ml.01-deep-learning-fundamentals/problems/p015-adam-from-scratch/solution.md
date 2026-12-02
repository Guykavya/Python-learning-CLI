## Approach

Adam keeps two running averages per parameter: `m` (the mean gradient, like momentum) and `v` (the mean squared gradient, like RMSProp).
Both start at zero, so for the first steps they are too small; dividing by `1 − β^t` corrects that bias (at `t = 1`, `m̂ = g` and
`v̂ = g²`, so the first step is `lr · g/|g| ≈ lr` in size). The step is `m̂ / (√v̂ + eps)`: a per-coordinate step size.

Decoupled weight decay (AdamW) adds `wd · p` to the **step**, after the Adam fraction. Added to the gradient instead (L2), it would be
divided by `√v̂` like everything else and lose its meaning.

## Code

```python
import numpy as np


class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        self.params, self.lr, self.t = params, lr, 0
        self.b1, self.b2 = betas
        self.eps, self.wd = eps, weight_decay
        self.m = [np.zeros_like(p, dtype=float) for p in params]
        self.v = [np.zeros_like(p, dtype=float) for p in params]

    def step(self, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g ** 2
            mhat = self.m[i] / (1 - self.b1 ** self.t)
            vhat = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * (mhat / (np.sqrt(vhat) + self.eps) + self.wd * p)
```

## Cost

`O(P)` time per step and `2P` extra numbers of memory (`m` and `v`), for `P` parameters. That memory is why Adam needs three times the
memory of the weights alone.

## Another way

PyTorch's `AdamW` first multiplies the weights by `(1 − lr · wd)` and then subtracts the Adam step. That is the same arithmetic in a
different order (the decay uses the old `p` in both forms). The chapter's version keeps the generic `Optimizer.step` loop and only
returns the update from `_update(i, g)`, so SGD, RMSProp and Adam share one in-place loop.
