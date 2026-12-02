## Approach

The quadratic piece has slope `e`; the linear piece has slope `δ·sign(e)`. Put together, the slope is `e` clipped to `[−δ, δ]`:
the Huber loss is MSE with its gradient clipped. Because the loss is a mean, each entry of the gradient carries a `1/N`.

## Code

```python
import numpy as np


def huber(pred, y, delta=1.0):
    e = np.asarray(pred, dtype=float) - np.asarray(y, dtype=float)
    a = np.abs(e)
    return float(np.mean(np.where(a <= delta, 0.5 * e ** 2, delta * (a - 0.5 * delta))))


def huber_grad(pred, y, delta=1.0):
    e = np.asarray(pred, dtype=float) - np.asarray(y, dtype=float)
    return np.clip(e, -delta, delta) / len(e)
```

## Cost

`O(N)` for both.

## Another way

Write the loss without `np.where`: with `q = np.minimum(|e|, δ)` (the clipped part) and `l = |e| − q` (the rest),
`huber = ½ q² + δ l`. It is the same function, and it shows the idea directly: the first `δ` of an error is paid quadratically,
everything beyond it linearly.
