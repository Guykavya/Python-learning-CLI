## Approach

`__init__` does the one-time work (reshape, generator); `__getitem__` does the per-fetch work (pick, maybe shift). A generator made
once and stored on the dataset gives a new shift on every call and the same sequence for the same seed. `torch.roll` returns a new
tensor, so `X` is never changed. Dimensions 1 and 2 of a `(1, 8, 8)` image are height and width.

## Code

```python
import numpy as np
import torch
from torch.utils.data import Dataset


class DigitImages(Dataset):
    def __init__(self, X, y, augment=False, seed=0):
        self.X, self.y, self.augment = X.reshape(-1, 1, 8, 8), y, augment
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = self.X[i]
        if self.augment:
            dy, dx = self.rng.integers(-1, 2, 2)
            img = torch.roll(img, shifts=(int(dy), int(dx)), dims=(1, 2))
        return img, self.y[i]
```

## Cost

O(64) per fetch. The reshape in `__init__` is a view, so it costs nothing.

## Another way

A `torch.Generator` seeded in `__init__` and `torch.randint(-1, 2, (2,), generator=self.g)`. Note that `torch.roll` wraps pixels
around the edge; a "shift with zero fill" (pad then crop) is more realistic for photos but makes no difference for these digits, whose
border pixels are almost always 0. With `num_workers > 0` each worker gets a copy of the dataset and therefore of the generator, so the
workers would repeat each other's shifts; real pipelines reseed per worker with `worker_init_fn`.
