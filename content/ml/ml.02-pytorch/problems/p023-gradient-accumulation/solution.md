## Approach

The big-batch mean is `(1/N) Σ l_i`. Split into `k` micro-batches of `N/k`: each micro-batch mean is `(k/N) Σ_{batch} l_i`, so dividing
it by `k` gives `(1/N) Σ_{batch} l_i`, and the `k` pieces add up to the big-batch mean. Gradients are linear, so the same holds for
the accumulated `.grad`. Clearing first makes the sum start from zero.

## Code

```python
import torch


def accumulate_grads(model, loss_fn, X, y, k):
    model.zero_grad()
    size = len(X) // k
    total = 0.0
    for i in range(k):
        xb, yb = X[i * size:(i + 1) * size], y[i * size:(i + 1) * size]
        loss = loss_fn(model(xb), yb) / k
        loss.backward()
        total += loss.item()
    return total
```

## Cost

The same arithmetic as one big batch, but peak activation memory is that of one micro-batch: memory falls by about `k`, time rises a
little (smaller matrix products are less efficient).

## Another way

`torch.split(X, len(X) // k)` gives the micro-batches. In a training loop, step and zero every `k` batches:
`if (i + 1) % k == 0: opt.step(); opt.zero_grad()`. With unequal micro-batches, weight each loss by `len(xb) / N` instead of `1 / k`.
Batch norm breaks the equality (its statistics depend on the micro-batch), as the chapter notes.
