## Approach

`log p_y = z_y − log Σ e^(z_j)`. The log-sum-exp is computed as `m + log Σ e^(z_j − m)`: every exponent is `≤ 0`, the largest term is 1,
so the sum is in `[1, C]` and its log is never `−inf`. No probability is ever formed, so nothing underflows either. Then pick the
true-class entry of each row and average.

## Code

```python
import numpy as np


def cross_entropy_with_logits(z, y):
    z = np.asarray(z, dtype=float)
    y = np.asarray(y)
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return float(-np.mean(log_p[np.arange(len(y)), y]))
```

## Cost

`O(N·C)`.

## Another way

`np.logaddexp.reduce(z, axis=1)` computes the log-sum-exp stably in one call; the loss is then
`np.mean(lse - z[np.arange(N), y])`. Libraries fuse softmax and cross-entropy into one function (PyTorch's `cross_entropy` takes
logits) for exactly this reason, and because the fused gradient is so simple (next problem).
