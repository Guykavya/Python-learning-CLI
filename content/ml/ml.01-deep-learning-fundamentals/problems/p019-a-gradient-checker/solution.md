## Approach

The central difference `(L(θ+ε) − L(θ−ε)) / 2ε` has an error of order `ε²`, so with `ε = 1e-6` in float64 it agrees with a correct
analytic gradient to about 7–10 digits. The relative error makes the comparison fair for gradients of any size; the floor `1e-12`
avoids `0/0` for a parameter the loss does not depend on. Restoring the saved value (not `+ε − 2ε + ε`) leaves the parameters bit for
bit as they were, so a later training step starts from the right place.

## Code

```python
import numpy as np


def grad_check(f, params, eps=1e-6):
    _, grads = f()
    worst = 0.0
    for p, g in zip(params, grads):
        for idx in np.ndindex(p.shape):
            old = p[idx]
            p[idx] = old + eps
            lp = f()[0]
            p[idx] = old - eps
            lm = f()[0]
            p[idx] = old
            num = (lp - lm) / (2 * eps)
            rel = abs(g[idx] - num) / max(abs(g[idx]) + abs(num), 1e-12)
            worst = max(worst, float(rel))
    return worst
```

## Cost

`1 + 2P` calls of `f` for `P` parameters: each call is a whole forward pass. That is why a gradient check runs on a tiny network and
a tiny batch, and never inside training (chapter section 6.8 measured it about 900 times slower than backpropagation).

## Another way

Reuse the chapter's `numerical_grad(lambda: f()[0], p, eps)` for each array and compare whole arrays with NumPy:
`np.max(np.abs(g - n) / np.maximum(np.abs(g) + np.abs(n), 1e-12))`. Same result, less code.
