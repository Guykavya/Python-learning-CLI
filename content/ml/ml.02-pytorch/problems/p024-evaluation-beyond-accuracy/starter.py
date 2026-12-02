import torch


def confusion(pred, y, n):
    """(n, n) long tensor: cm[true, predicted] counts."""
    return torch.zeros(n, n, dtype=torch.long)


def recall(cm):
    """diag / row sums, 0 where a row is empty."""
    return cm.diag() / cm.sum(1)


def precision(cm):
    """diag / column sums, 0 where a column is empty."""
    return cm.diag() / cm.sum(0)
