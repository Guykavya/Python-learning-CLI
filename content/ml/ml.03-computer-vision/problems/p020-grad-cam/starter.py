import torch
import torch.nn.functional as F


def grad_cam(model, x, c=None):
    """Return (cam (h, w) in [0, 1], class c as int, channel weights (K,)) for one image x of shape (1, C, H, W)."""
    maps = model.features(x).detach()
    K, h, w = maps.shape[1:]
    c = 0 if c is None else int(c)
    return torch.zeros(h, w), c, torch.zeros(K)          # TODO: gradient of the class score w.r.t. the maps, weights, ReLU, normalise
