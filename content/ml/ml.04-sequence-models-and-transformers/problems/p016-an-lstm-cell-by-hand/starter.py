import torch


def lstm_forward(x, w_ih, w_hh, b_ih, b_hh, state=None):
    """x: (B, T, D); weights in PyTorch's layout (4H, D), (4H, H), (4H,), (4H,), gates stacked as i, f, g, o.
    state: optional (h0, c0), each (B, H). Returns outputs (B, T, H) and (h_last, c_last)."""
    B, T, _ = x.shape
    H = w_hh.shape[1]
    h, c = x.new_zeros(B, H), x.new_zeros(B, H)
    return x.new_zeros(B, T, H), (h, c)                               # TODO: the gates, the cell, the loop
