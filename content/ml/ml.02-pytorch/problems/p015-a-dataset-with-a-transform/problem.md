# A Dataset with a transform

Chapter sections 4.1 and 4.3. A `Dataset` answers two questions: how many examples (`__len__`) and what is example `i`
(`__getitem__`). Because `__getitem__` runs **every time** an item is fetched, it is the natural place for random data augmentation.

Write `class DigitImages(torch.utils.data.Dataset)` with `DigitImages(X, y, augment=False, seed=0)`:

- `X` is a float32 tensor `(N, 64)` (the 8×8 digits, already scaled), `y` a `long` tensor `(N,)`.
- `len(ds)` is `N`.
- `ds[i]` returns `(img, label)`: `img` a float32 tensor of shape `(1, 8, 8)` (pixel `k` at row `k // 8`, column `k % 8`), `label` is
  `y[i]` (a 0-dim `long` tensor).
- With `augment=True`, each fetch shifts the image by a random `(dy, dx)` with each of `dy, dx` in `{-1, 0, 1}`, using
  `torch.roll(img, shifts=(dy, dx), dims=(1, 2))`. The random numbers come from a NumPy generator made **once** in `__init__` with
  `np.random.default_rng(seed)`, drawing `dy, dx = rng.integers(-1, 2, 2)` per fetch. So two datasets built with the same seed give
  the same sequence of fetched images.
- With `augment=False`, `ds[i]` is always exactly the unshifted image.
- Never change `X`.

## Example

```python
X = torch.arange(128, dtype=torch.float32).reshape(2, 64); y = torch.tensor([3, 7])
ds = DigitImages(X, y)
len(ds), ds[1][0].shape, ds[1][1].item()     # (2, torch.Size([1, 8, 8]), 7)
ds[0][0][0, 1, 0].item()                    # 8.0   (pixel 8 is row 1, column 0)
aug = DigitImages(X, y, augment=True, seed=0)
# aug[0][0] is ds[0][0] rolled by some (dy, dx) in {-1, 0, 1}^2; fetching again draws a new shift
```

The tests use the real digits (`fixtures/digits.npz`, loaded by the test and passed in as tensors).
