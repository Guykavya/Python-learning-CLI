## Approach

One matrix product computes all four gates for the whole batch; `chunk` splits them in PyTorch's order. The cell update is the
"additive path": keep a fraction `f` of the old cell and add `i ⊙ g`. The candidate `g` uses tanh so that it can add negative as well as
positive amounts; the gates use sigmoid so they act as soft switches in `(0, 1)`.

## Code

```python

import torch


def lstm_forward(x, w_ih, w_hh, b_ih, b_hh, state=None):
    """x: (B, T, D); weights in PyTorch's layout (4H, D), (4H, H), (4H,), (4H,), gates stacked as i, f, g, o.
    state: optional (h0, c0), each (B, H). Returns outputs (B, T, H) and (h_last, c_last)."""
    B, T, _ = x.shape
    H = w_hh.shape[1]
    if state is None:
        h, c = x.new_zeros(B, H), x.new_zeros(B, H)
    else:
        h, c = state
    outs = []
    for t in range(T):
        gates = x[:, t] @ w_ih.T + b_ih + h @ w_hh.T + b_hh           # (B, 4H): all four gates in one matmul
        i, f, g, o = gates.chunk(4, dim=1)
        i, f, g, o = torch.sigmoid(i), torch.sigmoid(f), torch.tanh(g), torch.sigmoid(o)
        c = f * c + i * g                                             # the additive cell path
        h = o * torch.tanh(c)
        outs.append(h)
    return torch.stack(outs, 1), (h, c)
```

## Complexity

O(T · B · 4H · (D + H)): four times the work of a plain RNN with the same `H`, and four times the recurrent weights (the chapter's
count for `D = 48`, `H = 128`: RNN 22,784, LSTM 91,136 parameters).

## Another way

The GRU (`gru_forward` in the chapter) merges the cell and hidden state and uses two gates (`r, z`) plus a candidate, stacked `r, z, n`.
Its reset gate multiplies only the recurrent part of the candidate (`tanh(i_n + r ⊙ h_n)`), which is why `nn.GRU` also keeps the two
biases separate.
