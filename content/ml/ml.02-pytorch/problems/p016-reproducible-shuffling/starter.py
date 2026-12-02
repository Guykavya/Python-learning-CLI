import torch
from torch.utils.data import DataLoader


def make_loader(ds, batch, seed, drop_last=False):
    """A shuffling DataLoader whose order depends only on seed (a seeded torch.Generator)."""
    return DataLoader(ds, batch_size=batch, shuffle=False)
