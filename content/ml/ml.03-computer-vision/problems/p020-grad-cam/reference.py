import torch
import torch.nn.functional as F


def grad_cam(model, x, c=None):
    model.eval()
    maps = model.features(x).detach().requires_grad_(True)       # (1, K, h, w), a leaf we can differentiate against
    logits = model.head(maps)
    c = int(logits.argmax(1)) if c is None else int(c)
    grad, = torch.autograd.grad(logits[0, c], maps)               # d score_c / d maps; parameters get no .grad
    w = grad.mean(dim=(2, 3))[0]                                  # (K,): one weight per channel
    cam = F.relu((w[:, None, None] * maps[0]).sum(0)).detach()    # (h, w)
    top = cam.max()
    if top > 0:
        cam = cam / top
    return cam, c, w.detach()
