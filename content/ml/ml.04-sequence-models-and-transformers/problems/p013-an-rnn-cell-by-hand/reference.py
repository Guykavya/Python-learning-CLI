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
