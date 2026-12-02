## Approach

Pick the batch's sequences, find their maximum length, allocate a padded tensor and a zero mask, and copy each sequence in.

## Code

```python
import numpy as np
import torch


def make_batch(ids, labels, idx, pad_id):
    seqs = [ids[i] for i in idx]
    L = max(map(len, seqs))
    x = torch.full((len(seqs), L), pad_id, dtype=torch.long)
    m = torch.zeros((len(seqs), L), dtype=torch.long)
    for j, s in enumerate(seqs):
        x[j, :len(s)] = torch.tensor(s)
        m[j, :len(s)] = 1
    y = None if labels is None else torch.tensor(np.asarray(labels)[list(idx)], dtype=torch.long)
    return x, m, y
```

## Complexity

`O(B·L)` per batch. Sorting examples by length into buckets ("length bucketing") reduces `L` further, at the cost of less random
batches.

## Another way

`torch.nn.utils.rnn.pad_sequence([torch.tensor(s) for s in seqs], batch_first=True, padding_value=pad_id)` pads in one call; the mask
is then `(x != pad_id)` only if `pad_id` never occurs inside a sequence, so building it from the lengths is safer. In `transformers`,
`DataCollatorWithPadding(tokenizer)` does this for you (chapter 4.4).
