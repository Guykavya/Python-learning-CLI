import torch
from torch import nn


class RunningMean(nn.Module):
    def __init__(self, dim, momentum=0.1):
        super().__init__()
        self.momentum = momentum
        self.mean = torch.zeros(dim)        # a plain attribute: not saved, not moved. Use register_buffer.

    def forward(self, x):
        # update only in train mode (self.training), without recording a graph
        self.mean = (1 - self.momentum) * self.mean + self.momentum * x.mean(0)
        return x - self.mean
