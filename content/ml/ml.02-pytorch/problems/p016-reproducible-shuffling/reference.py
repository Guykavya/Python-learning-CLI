import torch
from torch.utils.data import DataLoader


def make_loader(ds, batch, seed, drop_last=False):
    g = torch.Generator().manual_seed(seed)
    return DataLoader(ds, batch_size=batch, shuffle=True, generator=g, drop_last=drop_last)
