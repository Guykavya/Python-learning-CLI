## Approach

Random windows of `T + 1` consecutive tokens; the first `T` are the input, the last `T` are the target. Because the model predicts at
**every** position, one window gives `T` training examples at once (predict token 1 from token 0, token 2 from tokens 0..1, and so on).

## Code

```python

import torch


def get_batch(data, B, T, gen):
    """data: 1-D long tensor of token ids. Returns x, y of shape (B, T); y is x shifted by one position."""
    ix = torch.randint(0, len(data) - T - 1, (B,), generator=gen)
    x = torch.stack([data[i:i + T] for i in ix])
    y = torch.stack([data[i + 1:i + T + 1] for i in ix])
    return x, y
```

## Complexity

O(B · T) to copy the windows; nothing depends on the length of `data`.

## Another way

`ix[:, None] + torch.arange(T)` builds a `(B, T)` matrix of indices, and `data[idx]`, `data[idx + 1]` give `x` and `y` without a Python
loop. For an epoch-based pass instead of random windows, cut the text into consecutive non-overlapping chunks of `T + 1`.
