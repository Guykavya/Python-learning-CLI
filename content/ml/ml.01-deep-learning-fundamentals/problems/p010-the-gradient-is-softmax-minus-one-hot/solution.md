## Approach

For one example, `L_i = −z_y + log Σ_j e^(z_j)`. Differentiating: `∂L_i/∂z_k = −[k = y] + e^(z_k) / Σ e^(z_j) = p_k − onehot_k`. The
mean loss multiplies every term by `1/N`. The softmax is computed stably, as a new array, and the one-hot subtraction is a fancy-index
update of that new array.

## Code

```python
import numpy as np


def ce_grad(z, y):
    z = np.asarray(z, dtype=float)
    y = np.asarray(y)
    e = np.exp(z - z.max(axis=1, keepdims=True))
    p = e / e.sum(axis=1, keepdims=True)
    p[np.arange(len(y)), y] -= 1.0
    return p / len(y)
```

## Cost

`O(N·C)`, about the same as computing the loss itself. That is why libraries fuse softmax and cross-entropy.

## Another way

Build the one-hot matrix explicitly: `np.eye(C)[y]` has row `i` equal to the one-hot of `y[i]`; then
`(p - np.eye(C)[y]) / N`. It is clearer to read but allocates a `(C, C)` identity, wasteful for 50,000 classes.
