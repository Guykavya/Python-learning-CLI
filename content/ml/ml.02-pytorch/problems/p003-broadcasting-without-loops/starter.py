import torch


def standardise(x, dim):
    """(x - mean) / population std, both along dim, broadcast back to x's shape. No loops."""
    # mean = x.mean(dim, keepdim=True) ...
    return x


def pairwise_sq_dists(a, b):
    """(n, d) and (m, d) -> (n, m) squared distances. Hint: a[:, None, :] has shape (n, 1, d)."""
    return torch.zeros(len(a), len(b))
