## Approach

**standardise.** Reduce with `keepdim=True`: for `dim=0` the mean has shape `(1, d)`, which broadcasts against `(n, d)` by stretching the
size-1 dimension over the rows. The population standard deviation is the square root of the mean squared deviation, computed the same
way.

**pairwise_sq_dists.** Insert size-1 dimensions so that the subtraction itself builds every pair: `(n, 1, d) - (1, m, d) -> (n, m, d)`.
Squaring and summing over `d` leaves `(n, m)`.

## Code

```python
import torch


def standardise(x, dim):
    mean = x.mean(dim, keepdim=True)
    std = ((x - mean) ** 2).mean(dim, keepdim=True).sqrt()
    return (x - mean) / std


def pairwise_sq_dists(a, b):
    diff = a[:, None, :] - b[None, :, :]          # (n, 1, d) - (1, m, d) -> (n, m, d)
    return (diff ** 2).sum(-1)
```

## Cost

`standardise`: O(size of x). Distances: O(n · m · d) time and O(n · m · d) memory for `diff`, which is fine for small inputs and
wasteful for large ones.

## Another way

Expand the square: `|a_i - b_j|^2 = |a_i|^2 - 2 a_i·b_j + |b_j|^2`, i.e.
`(a**2).sum(1, keepdim=True) - 2 * a @ b.T + (b**2).sum(1)`. It needs only O(n · m) memory and one matrix product, but can give tiny
negative numbers from rounding (clamp with `.clamp_min(0)`). `torch.cdist(a, b) ** 2` is the library version. For the standard deviation,
`x.std(dim, keepdim=True, unbiased=False)` is the library's population std.
