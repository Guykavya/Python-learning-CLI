import torch
from torch import nn


def pad_collate(batch):
    seqs, labels = zip(*batch)
    padded = nn.utils.rnn.pad_sequence(list(seqs), batch_first=True, padding_value=0.0)
    lengths = torch.tensor([len(s) for s in seqs], dtype=torch.long)
    return padded, lengths, torch.tensor(labels, dtype=torch.long)
