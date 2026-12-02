import torch
import torch.nn.functional as F
from torch import nn


class ResBlock(nn.Module):
    """relu(shortcut(x) + f(x)); the shortcut is a 1x1 projection when the shape changes."""

    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
            nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out))
        self.shortcut = nn.Identity()                  # TODO: a projection when stride != 1 or c_in != c_out

    def forward(self, x):
        return F.relu(self.f(x))                       # TODO: add the shortcut
