import torch


def rnn_forward(x, w_ih, w_hh, b_ih, b_hh, h0=None):
    """x: (B, T, D). Returns outputs (B, T, H) and the last hidden state (B, H)."""
    B, T, _ = x.shape
    H = w_hh.shape[0]
    return x.new_zeros(B, T, H), x.new_zeros(B, H)                    # TODO: run the recurrence
