## Approach

Backpropagation from the last output to every input is one `backward()` call; the per-step gradient norm shows how the signal decays
with distance. The ratio between the first and last step summarises the decay in one number, which is stable in order of magnitude
across seeds, so a test can compare orders of magnitude safely.

## Code

```python

import torch
from torch import nn


def set_forget_bias(lstm, value):
    """Set the forget-gate slice of layer 0's biases: bias_ih_l0[H:2H] = value, bias_hh_l0[H:2H] = 0."""
    H = lstm.hidden_size
    with torch.no_grad():
        lstm.bias_ih_l0[H:2 * H] = value
        lstm.bias_hh_l0[H:2 * H] = 0.0


def grad_ratio(cell, seed=0, forget_bias=None, T=80, D=8, H=32, B=16):
    """|gradient at input step 0| / |gradient at input step T-1| for a loss on the last output only."""
    torch.manual_seed(seed)
    m = nn.RNN(D, H, batch_first=True) if cell == "rnn" else nn.LSTM(D, H, batch_first=True)
    if forget_bias is not None:
        set_forget_bias(m, forget_bias)
    x = torch.randn(B, T, D, requires_grad=True)
    out, _ = m(x)
    out[:, -1].sum().backward()
    g = x.grad.norm(dim=(0, 2))                                       # (T,): one norm per time step, over batch and features
    return (g[0] / g[-1]).item()
```

## Complexity

One forward and one backward pass over `T` steps: O(T · B · H · (D + H)) (times 4 for the LSTM). Well under a second for all six runs.

## Another way

The chapter's `grad_vs_distance` returns the whole curve (gradient norm at 1, 5, 10, 20, 40, 79 steps back) instead of one ratio; the
curve shows *where* the signal dies, which a single ratio hides. The bias can also be set to larger values: with bias 3 the chapter
measured 1.3e-2 at 79 steps back, but a forget gate stuck near 1 also makes it hard to *clear* the memory when the task needs it.
