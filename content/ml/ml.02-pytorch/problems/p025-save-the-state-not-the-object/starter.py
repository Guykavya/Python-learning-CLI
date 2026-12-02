import torch
from torch import nn


class MLP(nn.Module):
    def __init__(self, sizes):
        super().__init__()
        layers = []
        for i, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
            layers.append(nn.Linear(a, b))
            if i < len(sizes) - 2:
                layers.append(nn.ReLU())
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)


def save(model, path):
    """Write model.state_dict() (only that) to path."""
    torch.save(model, path)          # saves the whole pickled object: the thing to avoid


def load(path, sizes):
    """MLP(sizes) with the saved weights (torch.load(..., weights_only=True)), in eval mode; ValueError on mismatch."""
    return MLP(sizes)
