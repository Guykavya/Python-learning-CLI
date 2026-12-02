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
