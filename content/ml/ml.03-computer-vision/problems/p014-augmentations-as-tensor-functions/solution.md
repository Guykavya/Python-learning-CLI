## Approach

Every function draws a whole vector of random parameters (one per image) from the generator, then builds the result without touching
the input: padding and slicing make new tensors, `torch.where` picks between two tensors, and `cutout` writes into a clone. Passing the
generator explicitly, instead of relying on the global seed, is what makes an augmentation pipeline reproducible and independent of any
other random code that runs in between.

## Code

```python
import torch
import torch.nn.functional as F


def random_shift(x, gen, max_shift=1, fill=0.0):
    N, C, H, W = x.shape
    m = max_shift
    xp = F.pad(x, (m, m, m, m), value=fill)
    dy = torch.randint(0, 2 * m + 1, (N,), generator=gen)
    dx = torch.randint(0, 2 * m + 1, (N,), generator=gen)
    return torch.stack([xp[n, :, dy[n]:dy[n] + H, dx[n]:dx[n] + W] for n in range(N)])


def random_hflip(x, gen, p=0.5):
    flip = torch.rand(len(x), generator=gen) < p
    return torch.where(flip[:, None, None, None], x.flip(3), x)


def add_noise(x, gen, sigma=0.3):
    return x + sigma * torch.randn(x.shape, generator=gen, dtype=x.dtype)


def cutout(x, gen, size=2, fill=0.0):
    N, C, H, W = x.shape
    out = x.clone()
    ys = torch.randint(0, H - size + 1, (N,), generator=gen)
    xs = torch.randint(0, W - size + 1, (N,), generator=gen)
    for n in range(N):
        out[n, :, ys[n]:ys[n] + size, xs[n]:xs[n] + size] = fill
    return out


def compose(*fns):
    def run(x, gen):
        for f in fns:
            x = f(x, gen)
        return x
    return run
```

## Complexity

O(N·C·H·W) each. The Python loops over `N` in `random_shift` and `cutout` are fine for small batches; for big ones the same can be done
with index arithmetic (`gather`) or with `torch.roll` on a padded batch.

## Another way

torchvision's `RandomAffine(translate=...)`, `RandomHorizontalFlip`, `RandomErasing` (cutout) and `Compose` do the same on images
(section 6.6). They draw from the **global** generator, so reproducibility comes from seeding each data-loader worker.
