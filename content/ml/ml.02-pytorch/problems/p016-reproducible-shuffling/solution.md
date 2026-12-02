## Approach

The loader's random sampler draws its permutation from the generator it is given, or from the global state if it gets none. A private
seeded generator makes the sequence of epoch orders a function of `seed` alone: the first epoch uses the generator's first draw, the
second epoch the next draw, and so on, so epochs differ but runs repeat.

## Code

```python
import torch
from torch.utils.data import DataLoader


def make_loader(ds, batch, seed, drop_last=False):
    g = torch.Generator().manual_seed(seed)
    return DataLoader(ds, batch_size=batch, shuffle=True, generator=g, drop_last=drop_last)
```

## Cost

One random permutation of N indices per epoch: O(N).

## Another way

`torch.manual_seed(seed)` before building the loader works only if nothing else draws random numbers between the seed and each epoch
(model initialisation, dropout and augmentation all do). The private generator is robust to that. A `RandomSampler(ds,
generator=g)` passed as `sampler=` is the same thing written out.
