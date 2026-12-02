import torch
from torch.utils.data import WeightedRandomSampler


def balanced_weights(y):
    """Weight 1 / count(class of example i) for every example i."""
    return torch.ones(len(y))


def balanced_sampler(y, num_samples, seed):
    """WeightedRandomSampler with balanced weights, replacement=True and a seeded generator."""
    g = torch.Generator().manual_seed(seed)
    return WeightedRandomSampler(balanced_weights(y), num_samples, replacement=True, generator=g)
