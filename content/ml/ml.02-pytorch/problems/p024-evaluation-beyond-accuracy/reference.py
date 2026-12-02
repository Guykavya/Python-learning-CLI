import torch


def confusion(pred, y, n):
    return torch.bincount(y * n + pred, minlength=n * n).reshape(n, n)


def _safe_ratio(num, den):
    num, den = num.double(), den.double()
    return torch.where(den > 0, num / den.clamp_min(1), torch.zeros_like(num))


def recall(cm):
    return _safe_ratio(cm.diag(), cm.sum(1))


def precision(cm):
    return _safe_ratio(cm.diag(), cm.sum(0))
