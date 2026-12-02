import torch
from torch import nn


def pad_batch(seqs, pad_id=0):
    """seqs: list of lists of ids (each at least one id). Returns ids (B, T_max) long and mask (B, T_max) bool (True = real token)."""
    T = max(len(s) for s in seqs)
    return torch.zeros(len(seqs), T, dtype=torch.long), torch.ones(len(seqs), T, dtype=torch.bool)     # TODO


def masked_mean(x, mask):
    """x: (B, T, D), mask: (B, T) bool. The mean over the real positions only: (B, D)."""
    return x.mean(1)                                                       # TODO: ignore the padding


def make_embedding(V, D, pad_id=0):
    """An embedding whose pad row is zero and never learns."""
    return nn.Embedding(V, D)                                              # TODO
