# SmallCNN on the digits

Chapter section 9.3. A small convolutional network beats a fully connected one on images with fewer parameters, because each filter is
shared across all positions.

Write `class SmallCNN(nn.Module)` with `SmallCNN(channels=(16, 32), n_classes=10, dropout=0.0)` for `(N, 1, 8, 8)` images:

- Two stages, each: `Conv2d(kernel 3, padding 1)` → `BatchNorm2d` → `ReLU` → `MaxPool2d(2)`. The first conv has `channels[0]` filters,
  the second `channels[1]`. Side length: 8 → 4 → 2.
- A head: `Flatten` → `Dropout(dropout)` → `Linear(channels[1] * 2 * 2, n_classes)`. No activation at the end (logits).
- Parameter budget: **at most 7,000** for the defaults.

## Example

```python
m = SmallCNN()
m(torch.randn(7, 1, 8, 8)).shape                  # torch.Size([7, 10])
sum(p.numel() for p in m.parameters())            # 6186
sum(p.numel() for p in SmallCNN((8, 16)).parameters())   # 1946
```

The test trains your model with **its own loop** (Adam, lr 3e-3, 200 steps of 32 random training images, inputs standardised with the
training mean and std) on the 8×8 digits (`fixtures/digits.npz`) for three seeds, and expects test accuracy ≥ 0.80 each time. The
chapter's layout reaches about 0.98.
