import torch
from torch.utils.data import WeightedRandomSampler


def balanced_weights(y):
    counts = torch.bincount(y).float()
    return 1.0 / counts[y]


def balanced_sampler(y, num_samples, seed):
    g = torch.Generator().manual_seed(seed)
    return WeightedRandomSampler(balanced_weights(y), num_samples, replacement=True, generator=g)
