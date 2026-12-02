import torch


def standardise(x, dim):
    mean = x.mean(dim, keepdim=True)
    std = ((x - mean) ** 2).mean(dim, keepdim=True).sqrt()
    return (x - mean) / std


def pairwise_sq_dists(a, b):
    diff = a[:, None, :] - b[None, :, :]          # (n, 1, d) - (1, m, d) -> (n, m, d)
    return (diff ** 2).sum(-1)
