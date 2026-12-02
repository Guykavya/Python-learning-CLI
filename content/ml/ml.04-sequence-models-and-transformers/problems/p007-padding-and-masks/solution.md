## Approach

The mask is computed once from the lengths by broadcasting `arange(T)` against the lengths, and from then on every operation that
combines positions uses it: a mean sums only the real positions and divides by their number. `padding_idx` handles the other half: it
initialises the pad row to zeros and zeroes its gradient in every backward pass, so the pad vector stays zero forever.

## Code

```python

import torch
from torch import nn


def pad_batch(seqs, pad_id=0):
    """seqs: list of lists of ids (each at least one id). Returns ids (B, T_max) long and mask (B, T_max) bool (True = real token)."""
    T = max(len(s) for s in seqs)
    ids = torch.tensor([list(s) + [pad_id] * (T - len(s)) for s in seqs], dtype=torch.long)
    lengths = torch.tensor([len(s) for s in seqs])
    mask = torch.arange(T)[None, :] < lengths[:, None]
    return ids, mask


def masked_mean(x, mask):
    """x: (B, T, D), mask: (B, T) bool. The mean over the real positions only: (B, D)."""
    m = mask.unsqueeze(-1).to(x.dtype)                                     # (B, T, 1)
    return (x * m).sum(1) / m.sum(1)


def make_embedding(V, D, pad_id=0):
    """An embedding whose pad row is zero and never learns."""
    return nn.Embedding(V, D, padding_idx=pad_id)
```

## Complexity

`pad_batch`: O(B · T). `masked_mean`: O(B · T · D), the same as a plain mean.

## Another way

`torch.nn.utils.rnn.pad_sequence(list_of_tensors, batch_first=True, padding_value=pad_id)` pads for you. Note that `padding_idx` alone
does **not** make padding harmless: the zero vector still takes part in a plain mean (it pulls the mean towards 0), in an RNN's steps
and in attention, so a mask is needed anyway. The loss is masked the same way, for example with `F.cross_entropy(..., ignore_index=pad_id)`.
