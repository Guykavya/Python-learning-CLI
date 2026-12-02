import torch
from torch import nn


class SmallCNN(nn.Module):
    """Two conv stages (conv 3x3 pad 1 -> BatchNorm2d -> ReLU -> MaxPool2d(2)), then Flatten -> Dropout -> Linear."""

    def __init__(self, channels=(16, 32), n_classes=10, dropout=0.0):
        super().__init__()
        c1, c2 = channels
        # self.features = nn.Sequential(...)      # (N, 1, 8, 8) -> (N, c2, 2, 2)
        # self.head = nn.Sequential(...)          # -> (N, n_classes)
        self.head = nn.Linear(64, n_classes)

    def forward(self, x):
        return self.head(x.flatten(1))
