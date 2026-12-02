## Approach

Multiply top and bottom of `e^(z_i) / Σ e^(z_j)` by `e^(−m)`: the result is `e^(z_i − m) / Σ e^(z_j − m)`, the same value. Choosing
`m = max(z)` makes every exponent `≤ 0`, so nothing overflows, and the largest term is `e^0 = 1`, so the sum is at least 1 and never 0.
`axis=-1` with `keepdims=True` makes one function work for 1-D and 2-D inputs.

## Code

```python
import numpy as np


def softmax(z):
    z = np.asarray(z, dtype=float)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)
```

## Cost

`O(N·C)`: one pass for the maximum, one for `exp`, one for the sum.

## Another way

Through the log-sum-exp: `np.exp(z - logsumexp(z))`, where `logsumexp(z) = m + log Σ e^(z − m)`. This is the form the cross-entropy
uses (section 4.2), so many libraries compute `log_softmax` first and exponentiate only when they need the probabilities.
