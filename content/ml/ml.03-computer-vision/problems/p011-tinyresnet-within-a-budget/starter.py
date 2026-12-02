import torch
import torch.nn.functional as F
from torch import nn


class ResBlock(nn.Module):
    """relu(shortcut(x) + f(x)); see p009 and chapter section 4.3."""

    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.f = nn.Sequential(nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False), nn.BatchNorm2d(c_out))
        self.shortcut = nn.Identity()                     # TODO

    def forward(self, x):
        return F.relu(self.f(x))                          # TODO


class TinyResNet(nn.Module):
    """stem -> ResBlocks -> down-sampling ResBlock -> global average pool -> Linear. At most 20,000 parameters."""

    def __init__(self, n_classes=10, widths=(16, 32), blocks_per_stage=1):
        super().__init__()
        self.features = nn.Identity()                     # TODO
        self.head = nn.Sequential(nn.Flatten(), nn.Linear(64, n_classes))   # TODO

    def forward(self, x):
        return self.head(self.features(x))
