## Approach

Zero out padded positions by multiplying with the mask (broadcast over channels), sum over time, and divide by the count of real
tokens. Clamping the count at 1 turns an empty row into zeros instead of `0/0 = nan`.

## Code

```python
import torch


def masked_mean(hidden, mask):
    m = mask.to(hidden.dtype).unsqueeze(-1)
    return (hidden * m).sum(1) / m.sum(1).clamp(min=1)
```

## Complexity

`O(B·T·C)`, one pass.

## Another way

`[CLS]` pooling takes `hidden[:, 0]`; the chapter measured mean pooling slightly better for BERT-mini (0.736 against 0.714). Note that
multiplying by the mask is not enough if padded vectors could be `inf` or `nan` (`0 * inf = nan`); then use
`hidden.masked_fill(~mask.bool()[..., None], 0)` first.
