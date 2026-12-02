## Approach

Unzip the batch, pad the sequences to the longest one (zeros at the end, batch first), and record the true lengths before they are
lost in the padding. The order of the batch is kept, so `lengths[i]` and `labels[i]` describe row `i`.

## Code

```python
import torch
from torch import nn


def pad_collate(batch):
    seqs, labels = zip(*batch)
    padded = nn.utils.rnn.pad_sequence(list(seqs), batch_first=True, padding_value=0.0)
    lengths = torch.tensor([len(s) for s in seqs], dtype=torch.long)
    return padded, lengths, torch.tensor(labels, dtype=torch.long)
```

## Cost

O(B · L_max) time and memory. Batches of very different lengths waste space on padding; sorting the dataset into **buckets** of similar
lengths reduces it (ml.04).

## Another way

By hand: `padded = torch.zeros(B, L_max)` and `padded[i, :len(s)] = s` in a loop over the batch. Sorting by length (descending) was
needed by `pack_padded_sequence` with `enforce_sorted=True`; with `enforce_sorted=False` it is not, and keeping the order is simpler.
