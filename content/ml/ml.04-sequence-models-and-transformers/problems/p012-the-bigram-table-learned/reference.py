import torch
import torch.nn.functional as F
from torch import nn


class BigramLM(nn.Module):
    def __init__(self, V):
        super().__init__()
        self.table = nn.Embedding(V, V)                       # row = current token, columns = scores for the next token

    def forward(self, x):
        return self.table(x)                                  # (B, T) -> (B, T, V); also (N,) -> (N, V)


def train_bigram(data, V, steps=150, lr=0.5, seed=0):
    """Full-batch Adam on every (current, next) pair of `data`. Returns the trained model."""
    torch.manual_seed(seed)
    model = BigramLM(V)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    x, y = data[:-1], data[1:]
    for _ in range(steps):
        loss = F.cross_entropy(model(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model
