## Hint 1

Where should the random generator be created so that (a) each fetch gets a new shift and (b) two datasets with the same seed give
the same shifts? What happens if you create it inside `__getitem__`?

## Hint 2

In `__init__`: reshape `X` to `(-1, 1, 8, 8)` once and make `self.rng = np.random.default_rng(seed)`. In `__getitem__`: take the image,
and if augmenting draw `dy, dx = self.rng.integers(-1, 2, 2)` and roll with `shifts=(int(dy), int(dx))` on `dims=(1, 2)` (height and
width, not the channel).

## Hint 3

```text
__init__: self.X = X.reshape(-1, 1, 8, 8); self.y = y; self.augment = augment; self.rng = default_rng(seed)
__len__: return len(self.y)
__getitem__(i):
    img = self.X[i]
    if augment: dy, dx = rng.integers(-1, 2, 2); img = roll(img, (dy, dx), dims (1, 2))
    return img, self.y[i]
```
