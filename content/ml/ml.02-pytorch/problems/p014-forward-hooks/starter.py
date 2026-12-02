import torch
from torch import nn


def activation_stats(model, x, layer_type=nn.ReLU):
    """{name: (mean, std)} of each layer_type module's output for one forward pass; all hooks removed afterwards."""
    stats = {}
    # handles = [...register_forward_hook(...) for name, m in model.named_modules() if isinstance(m, layer_type)]
    # try: run the model under no_grad   finally: remove every handle
    return stats
