## Approach

Each library keeps its own global generator; seed each one. `torch.manual_seed` covers weight initialisation, dropout and unseeded
`DataLoader` shuffling (on the CPU, and on every GPU as well).

## Code

```python
import random

import numpy as np
import torch


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
```

## Cost

Constant time.

## Another way

Prefer **local** generators where you can: `np.random.default_rng(seed)` passed to your functions, and `torch.Generator().manual_seed(s)`
passed to `DataLoader` and `randperm` (problem p016). Then unrelated code cannot shift your random stream. `seed_everything` is the
safety net for code you do not control. On a GPU, exact repeatability also needs `torch.use_deterministic_algorithms(True)` and, for
`DataLoader` workers, a `worker_init_fn`. Seeding makes runs repeatable; it does not make one seed representative: report the spread
over several seeds (section 8.3).
