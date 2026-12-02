# Backward for an MLP

Chapter sections 6.1, 6.4 and 6.5. `solution.py` already holds the chapter's `MLP` class: `__init__`, `params()`, `forward(X)` (which
saves `self.A` and `self.Z`) and `loss_and_grads(X, y)`. Write the missing method:

```python
def backward(self, dlogits):
    """dlogits: dL/d(logits), shape (N, C), already divided by N.
    Return [dW0, db0, dW1, db1, ...], the same order as params()."""
```

What `forward` saved for you, for a network with layers `0 … L−1`:

```text
self.A[0] = X                      the input
self.Z[i] = self.A[i] @ W[i] + b[i]           pre-activation of layer i
self.A[i + 1] = act(self.Z[i])     for hidden layers;  the last A is the logits (no activation)
```

Walk backwards from `dZ = dlogits` (the chain rule of section 6.1):

```text
dW[i] = A[i]ᵀ dZ          db[i] = dZ summed over the batch rows
dZ (for layer i − 1) = (dZ W[i]ᵀ) ⊙ act'(Z[i − 1])
```

It must work for `act="relu"` and `act="tanh"` and for any number of layers (even none hidden: `sizes=[5, 4]`). It must not change
`dlogits` or the weights.

The test compares every entry of every gradient with **central finite differences** in float64 (`eps = 1e-6`): the relative error
`|a − n| / max(|a| + |n|, 1e-8)` must be below `1e-6`. The test keeps every hidden pre-activation at `|z| > 1e-3`, so the ReLU kink at 0
never spoils the comparison.

## Example

```text
net = MLP([4, 6, 3], act="tanh", seed=0)
logits = net.forward(X)                         # X has shape (7, 4)
grads = net.backward(dlogits)                   # dlogits has shape (7, 3)
[g.shape for g in grads]  ->  [(4, 6), (6,), (6, 3), (3,)]
```
