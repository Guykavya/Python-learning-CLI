## Approach

Write Adam exactly as in chapter section 5.2 and put each decay in its own place: L2 inside the gradient, decoupled decay outside
the rescaling. `adam_first_step` is the `t = 1` case written out; `adam_run` is the loop.

## Code

```python
import numpy as np


def adam_first_step(w, g, lr, wd_decoupled=0.0, betas=(0.9, 0.999), eps=1e-8):
    w, g = np.asarray(w, float), np.asarray(g, float)
    b1, b2 = betas
    m = (1 - b1) * g
    v = (1 - b2) * g ** 2
    m_hat, v_hat = m / (1 - b1), v / (1 - b2)
    return w - lr * m_hat / (np.sqrt(v_hat) + eps) - lr * wd_decoupled * w


def adam_run(w0, grad_fn, lr, steps, l2=0.0, wd=0.0, betas=(0.9, 0.999), eps=1e-8):
    w = np.array(w0, dtype=float)
    b1, b2 = betas
    m, v = np.zeros_like(w), np.zeros_like(w)
    for t in range(1, steps + 1):
        g = grad_fn(w) + l2 * w
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g ** 2
        m_hat, v_hat = m / (1 - b1 ** t), v / (1 - b2 ** t)
        w = w - lr * m_hat / (np.sqrt(v_hat) + eps) - lr * wd * w
    return w
```

## Why the two differ (the numbers of the example)

With L2 the gradient is `[10.2, −0.09, 1.05]`; Adam turns it into its sign `[1, −1, 1]`, so the weights move by `[−0.01, +0.01, −0.01]`.
For the second weight the L2 term `−0.1` flipped the sign of its tiny gradient `0.01`, so it moves a full `lr` towards zero: the decay
wins only because the loss gradient was tiny. For the first weight the decay term `0.2` is invisible next to `10`. AdamW gives
`[−0.012, −0.009, −0.0105]`: the Adam step plus `lr·λ·w` for every weight, in proportion to the weight.

The last test shows it over 20 steps: with L2, a weight with a large constant gradient gets almost no decay, and a weight with no
gradient is pushed by about `lr` per step (Adam normalises the tiny `λw` up to a full step). With AdamW both shrink by about
`lr·λ·w` per step.

## Cost

`O(P)` per step for `P` parameters.

## Another way

Some libraries apply the decoupled decay **before** the Adam step (`w *= 1 − lr·λ`, then the Adam update). The difference is of order
`lr²·λ` and does not matter in practice, but it would fail a `1e-12` comparison, so the statement fixes the order.
