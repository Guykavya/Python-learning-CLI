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
