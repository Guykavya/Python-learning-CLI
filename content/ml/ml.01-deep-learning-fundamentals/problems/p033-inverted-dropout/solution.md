## Approach

Store the scaled mask on the object in `forward`; `backward` multiplies by it. Because the mask already contains the `1/(1 − p)`
scale, the forward pass and the backward pass are both "multiply by the mask", which is the derivative of `x ↦ x · mask`.

## Code

```python
import numpy as np


class Dropout:
    def __init__(self, p=0.5, seed=0):
        if not 0 <= p < 1:
            raise ValueError(f"p must be in [0, 1), got {p}")
        self.p, self.rng, self.mask = p, np.random.default_rng(seed), None

    def forward(self, x, train=True):
        if not train or self.p == 0:
            self.mask = None
            return x
        self.mask = (self.rng.random(x.shape) >= self.p) / (1 - self.p)
        return x * self.mask

    def backward(self, dout):
        return dout if self.mask is None else dout * self.mask
```

## Why the mean is kept

Each value survives with probability `1 − p` and is then `x/(1 − p)`, so its expected value is `(1 − p) · x/(1 − p) = x`. Over
400,000 values the sample mean lands within a fraction of a percent of `x`.

## Cost

`O(size of x)` random numbers per training forward.

## Another way

"Classic" dropout leaves the survivors unscaled in training and multiplies by `1 − p` at evaluation time. It gives the same expected
values, but every prediction path must remember to scale; inverted dropout puts the whole difference into training, which is why
frameworks use it. `rng.binomial(1, 1 − p, x.shape)` draws the same kind of mask.
