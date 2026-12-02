import torch
import torch.nn.functional as F
from torch import nn


class BigramLM(nn.Module):
    def __init__(self, V):
        super().__init__()
        self.table = nn.Embedding(V, V)

    def forward(self, x):
        return self.table(x)


def train_bigram(data, V, steps=150, lr=0.5, seed=0):
    """Full-batch Adam on every (current, next) pair of `data`. Returns the trained model."""
    torch.manual_seed(seed)
    model = BigramLM(V)
    # TODO: train on inputs data[:-1] and targets data[1:]
    return model
