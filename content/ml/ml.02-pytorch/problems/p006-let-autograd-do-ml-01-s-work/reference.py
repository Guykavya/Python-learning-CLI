import torch
import torch.nn.functional as F


def grads(params, X, y):
    p = {k: v.detach().clone().requires_grad_(True) for k, v in params.items()}
    logits = torch.tanh(X @ p["W1"] + p["b1"]) @ p["W2"] + p["b2"]
    loss = F.cross_entropy(logits, y)
    loss.backward()
    return loss.item(), {k: v.grad for k, v in p.items()}
