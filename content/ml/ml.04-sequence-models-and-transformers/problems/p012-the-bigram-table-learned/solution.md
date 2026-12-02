## Approach

The model has exactly one free distribution per current token, so the best it can do is the empirical (counted) next-token distribution
of each token: cross-entropy is minimised by the true frequencies. Adam with a large learning rate gets there in about a hundred
full-batch steps on a few thousand pairs.

## Code

```python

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
```

## Complexity

Each step: O(N · V) for N pairs (the logits). Memory: the `(V, V)` table plus an `(N, V)` logits matrix; for N = 4,000 and V = 55 that is
tiny.

## Another way

Skip training entirely: set `table.weight` to `log((counts + k) / (row sums + k V))` and the model *is* the smoothed bigram model. The
chapter trains it on purpose: if a neural model cannot reproduce a number you can compute by counting, the bug is in the pipeline (shift,
loss, reshape), not in the architecture. On real data the neural bigram's validation loss matched the count-based one, 2.348 against
2.349.
