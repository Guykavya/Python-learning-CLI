## Approach

One forward call per chunk turns `N` small matrix products into `ceil(N / batch_size)` large ones, which the BLAS library runs at full
speed; the per-call Python and dispatch overhead is paid a few times instead of `N` times. Chunking caps the memory of the activations.
Eval mode makes the predictions deterministic (dropout off) and `no_grad` skips the graph.

## Code

```python
import torch


def batch_predict(model, X, batch_size=4096):
    model.eval()
    with torch.no_grad():
        return torch.cat([model(X[i:i + batch_size]).argmax(1) for i in range(0, len(X), batch_size)])
```

## Cost

Same arithmetic as the loop, O(N · parameters), but with `ceil(N / batch_size)` calls instead of `N`. Memory: activations of one chunk.

## Another way

`torch.split(X, batch_size)` yields the chunks. Or a `DataLoader(TensorDataset(X), batch_size=batch_size)` (no shuffle), which also
works for datasets that do not fit in memory. `torch.inference_mode()` is a slightly faster version of `no_grad` for pure inference.
