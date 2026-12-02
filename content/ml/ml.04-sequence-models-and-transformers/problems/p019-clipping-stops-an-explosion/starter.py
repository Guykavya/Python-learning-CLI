import torch
import torch.nn.functional as F


def train_steps(model, x, y, steps=50, lr=0.1, clip=None):
    """Full-batch SGD on (x, y). Returns the list of the `steps` losses (Python floats), recorded before each update."""
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()                                                   # TODO: clip the gradient norm when clip is not None
        losses.append(loss.item())
    return losses
