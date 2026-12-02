import torch
from torch import nn


def pad_collate(batch):
    """[(1-D seq, int label), ...] -> (padded (B, L_max) with zeros, lengths long (B,), labels long (B,))."""
    seqs, labels = zip(*batch)
    return nn.utils.rnn.pad_sequence(seqs, batch_first=True), torch.tensor(labels)
