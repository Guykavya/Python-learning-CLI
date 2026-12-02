import torch
from torch import nn


def activation_stats(model, x, layer_type=nn.ReLU):
    stats = {}

    def make_hook(name):
        def hook(module, inputs, out):
            stats[name] = (out.mean().item(), out.std().item())
        return hook

    handles = [m.register_forward_hook(make_hook(name))
               for name, m in model.named_modules() if isinstance(m, layer_type)]
    try:
        with torch.no_grad():
            model(x)
    finally:
        for h in handles:
            h.remove()
    return stats
