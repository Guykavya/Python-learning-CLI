## Approach

The recurrence is a Python loop over time with the same weights at every step: that is "weight sharing across time", the reason an RNN
handles sequences of any length with a fixed number of parameters. Everything inside the loop is batched over `B`.

## Code

```python

import torch


def rnn_forward(x, w_ih, w_hh, b_ih, b_hh, h0=None):
    """x: (B, T, D). Returns outputs (B, T, H) and the last hidden state (B, H)."""
    B, T, _ = x.shape
    h = x.new_zeros(B, w_hh.shape[0]) if h0 is None else h0          # zeros in x's dtype (float64 stays float64)
    outs = []
    for t in range(T):                                               # the loop IS the recurrence
        h = torch.tanh(x[:, t] @ w_ih.T + b_ih + h @ w_hh.T + b_hh)
        outs.append(h)
    return torch.stack(outs, dim=1), h
```

## Complexity

O(T · B · H · (D + H)) multiplications, and `T` steps that **must** run one after another: the hidden state is a chain. That sequential
chain is what the transformer removes.

## Another way

`torch.nn.RNNCell` is one step of the same computation; `nn.RNN` runs the loop in C++ (or cuDNN) and supports several layers and both
directions. Precomputing `x @ W_ih^T + b_ih` for all steps at once (one big matrix product before the loop) is a common speed-up, since
only the `h @ W_hh^T` part depends on the previous step.
