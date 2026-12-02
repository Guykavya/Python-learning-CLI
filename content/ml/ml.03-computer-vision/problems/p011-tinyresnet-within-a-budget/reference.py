import torch
import torch.nn.functional as F
from torch import nn


class ResBlock(nn.Module):
    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
            nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out))
        if stride == 1 and c_in == c_out:
            self.shortcut = nn.Identity()
        else:
            self.shortcut = nn.Sequential(nn.Conv2d(c_in, c_out, 1, stride=stride, bias=False), nn.BatchNorm2d(c_out))

    def forward(self, x):
        return F.relu(self.shortcut(x) + self.f(x))


class TinyResNet(nn.Module):
    def __init__(self, n_classes=10, widths=(16, 32), blocks_per_stage=1):
        super().__init__()
        w1, w2 = widths
        layers = [nn.Conv2d(1, w1, 3, padding=1, bias=False), nn.BatchNorm2d(w1), nn.ReLU()]
        layers += [ResBlock(w1, w1) for _ in range(blocks_per_stage)]
        layers += [ResBlock(w1, w2, stride=2)] + [ResBlock(w2, w2) for _ in range(blocks_per_stage - 1)]
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(w2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))
