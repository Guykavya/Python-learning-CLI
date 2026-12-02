## Approach

Each layer turns the current activations `A` (shape `(N, d_in)`) into `Z = A @ W + b` (shape `(N, d_out)`); broadcasting adds `b` to
every row. Hidden layers then apply the non-linearity; the last layer keeps the raw scores, because the loss (softmax plus
cross-entropy, section 4) works on logits.

## Code

```python
import numpy as np


def forward(X, params, act=np.tanh):
    A = np.asarray(X, dtype=float)
    for i, (W, b) in enumerate(params):
        Z = A @ W + b
        A = act(Z) if i < len(params) - 1 else Z
    return A
```

## Cost

One matrix product per layer: `O(N · d_in · d_out)` summed over the layers. The batch is processed at once, which is why
batch-first shapes are fast.

## Another way

Split the list: `for W, b in params[:-1]: A = act(A @ W + b)`, then `W, b = params[-1]; return A @ W + b`. It avoids the index
test but needs care when `params` has one layer (the first loop then runs zero times, which is correct).
