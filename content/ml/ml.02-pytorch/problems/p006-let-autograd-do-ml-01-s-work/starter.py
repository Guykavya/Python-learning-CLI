import torch
import torch.nn.functional as F


def grads(params, X, y):
    """Return (loss as a float, {name: gradient}) for logits = tanh(X @ W1 + b1) @ W2 + b2 and mean cross-entropy."""
    # 1. make copies of the parameters that require gradients (leave the caller's tensors alone)
    # 2. forward, loss, loss.backward()
    # 3. read .grad of each copy
    g = {k: torch.zeros_like(v) for k, v in params.items()}
    return 0.0, g
