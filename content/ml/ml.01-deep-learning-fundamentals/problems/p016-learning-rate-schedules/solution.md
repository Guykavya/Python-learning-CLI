## Approach

Each schedule is one formula. The only care points are the boundaries: `//` makes step decay change exactly at multiples of `every`;
the cosine maps `t ∈ [0, T]` to an angle in `[0, π]`; the warm-up uses `t + 1` so that the first step already trains, and the cosine
after it starts its own clock at `t − warm` and runs for `T − warm` steps, so it ends at 0 exactly at `T`.

## Code

```python
import math


def step_decay(t, lr0=0.1, drop=0.5, every=30):
    return lr0 * drop ** (t // every)


def cosine(t, T=100, lr0=0.1, lr_min=0.0):
    return lr_min + 0.5 * (lr0 - lr_min) * (1 + math.cos(math.pi * t / T))


def warmup_cosine(t, T=100, warm=10, lr0=0.1):
    if t < warm:
        return lr0 * (t + 1) / warm
    return cosine(t - warm, T - warm, lr0)
```

## Cost

`O(1)` per call. In a training loop you call it once per step and write the value into the optimiser (`opt.lr = warmup_cosine(t)`).

## Another way

Instead of a function of `t`, a scheduler object can keep its own counter and set `opt.lr` on each `step()` call; that is how PyTorch's
`torch.optim.lr_scheduler` works (ml.02). The pure-function form is easier to test and to plot.
