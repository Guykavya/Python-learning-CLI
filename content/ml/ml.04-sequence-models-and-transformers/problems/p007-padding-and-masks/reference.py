import torch
from torch import nn


def pad_batch(seqs, pad_id=0):
    """seqs: list of lists of ids (each at least one id). Returns ids (B, T_max) long and mask (B, T_max) bool (True = real token)."""
    T = max(len(s) for s in seqs)
    ids = torch.tensor([list(s) + [pad_id] * (T - len(s)) for s in seqs], dtype=torch.long)
    lengths = torch.tensor([len(s) for s in seqs])
    mask = torch.arange(T)[None, :] < lengths[:, None]
    return ids, mask


def masked_mean(x, mask):
    """x: (B, T, D), mask: (B, T) bool. The mean over the real positions only: (B, D)."""
    m = mask.unsqueeze(-1).to(x.dtype)                                     # (B, T, 1)
    return (x * m).sum(1) / m.sum(1)


def make_embedding(V, D, pad_id=0):
    """An embedding whose pad row is zero and never learns."""
    return nn.Embedding(V, D, padding_idx=pad_id)
