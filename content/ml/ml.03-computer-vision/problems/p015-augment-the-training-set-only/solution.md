## The two bugs

1. **Augmentation in every split.** `__getitem__` ignored `self.train`, so validation images were randomly shifted, and differently on
   every read because the generator moves on. The validation score measured "accuracy on randomly shifted images, this time".
2. **Evaluation in train mode.** Right after training the model is in train mode: dropout drops a random half of the features, and
   batch norm normalises with the statistics of each validation **batch** and updates its running statistics with them. The score is
   random, and evaluating even changes the model.

## Code

```python
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset


def random_shift(x, gen, max_shift=1, fill=0.0):
    """x: ONE image (C, H, W). Move it by up to max_shift pixels in each direction, filling with `fill`."""
    C, H, W = x.shape
    m = max_shift
    xp = F.pad(x, (m, m, m, m), value=fill)
    dy, dx = torch.randint(0, 2 * m + 1, (2,), generator=gen).tolist()
    return xp[:, dy:dy + H, dx:dx + W]


class DigitsDataset(Dataset):
    """Items are (image (1, 8, 8), label). `train=True` marks the training split."""

    def __init__(self, X, y, train, seed=0):
        self.X, self.y, self.train = X, y, train
        self.gen = torch.Generator().manual_seed(seed)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        x = self.X[i]
        if self.train:                                   # augment the training split only
            x = random_shift(x, self.gen)
        return x, int(self.y[i])


def evaluate(model, dataset, batch_size=64):
    """Accuracy of `model` on `dataset`, as a float."""
    loader = DataLoader(dataset, batch_size=batch_size)
    model.eval()                                         # dropout off, batch norm uses its running statistics
    correct = 0
    with torch.no_grad():
        for xb, yb in loader:
            correct += (model(xb).argmax(1) == yb).sum().item()
    return correct / len(dataset)
```

## Complexity

Unchanged: one pass over the dataset. `no_grad` saves the memory of the autograd graph.

## Another way

Give the dataset a `transform` argument (as torchvision datasets do) and pass the augmentation only when building the training dataset:
`DigitsDataset(X_tr, y_tr, transform=random_shift)` and `DigitsDataset(X_va, y_va, transform=None)`. Then there is no flag that can be
forgotten. Use the `@torch.no_grad()` decorator on `evaluate`, as the chapter's `evaluate` does (section 5.1).
