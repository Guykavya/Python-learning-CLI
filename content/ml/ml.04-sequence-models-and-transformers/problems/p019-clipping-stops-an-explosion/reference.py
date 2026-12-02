import torch
import torch.nn.functional as F


def train_steps(model, x, y, steps=50, lr=0.1, clip=None):
    """Full-batch SGD on (x, y). Returns the list of the `steps` losses (Python floats), recorded before each update."""
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        logits = model(x)                                            # (B, T, V)
        loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        if clip is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), clip)  # rescale the global norm to at most `clip`
        opt.step()
        losses.append(loss.item())
    return losses
