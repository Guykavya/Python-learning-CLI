# Augment the training set only

Chapter sections 6.1 and 5.1. Two rules: **augment the training data only** (validation and test images must be untouched, or you
measure something else), and **evaluate in eval mode** (dropout off, batch norm on its running statistics).

The code below is in your `solution.py`. A colleague reports: "the validation accuracy changes every time I call `evaluate`, even though
I did not train in between." It contains **two** bugs, one for each rule. Fix them without changing what the code is for (the
training split must still be augmented).

```python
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
        x = random_shift(self.X[i], self.gen)
        return x, int(self.y[i])


def evaluate(model, dataset, batch_size=64):
    """Accuracy of `model` on `dataset`, as a float."""
    loader = DataLoader(dataset, batch_size=batch_size)
    correct = 0
    for xb, yb in loader:
        correct += (model(xb).argmax(1) == yb).sum().item()
    return correct / len(dataset)
```

What "fixed" means, as the tests check it (on the 8x8 digits, with a CNN that has batch norm and dropout and was just trained, so it is
in train mode):

- A validation item (`train=False`) is exactly the stored image, every time it is read.
- A training item is still randomly shifted (reading item 0 thirty times gives more than one version), reproducibly for a given seed.
- `evaluate` called twice in a row returns the **same** accuracy, equal to the accuracy of the model in eval mode, and does not change
  the batch-norm running statistics.

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```text
val = DigitsDataset(X_val, y_val, train=False)
torch.equal(val[0][0], X_val[0])                     # True after the fix (False before: the image was shifted)
evaluate(model, val) == evaluate(model, val)         # True after the fix
```
