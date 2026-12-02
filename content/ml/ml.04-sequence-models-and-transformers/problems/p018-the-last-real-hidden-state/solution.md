## Approach

The answer for row `b` sits at time step `lengths[b] - 1`, so pairing the index vectors `arange(B)` and `lengths - 1` picks every
sequence's last real output in one gather. For a single-layer, one-directional RNN the output at step `t` *is* the hidden state at step
`t`, so this equals what packing returns.

## Code

```python

import torch


def last_states(outputs, lengths):
    """outputs: (B, T, H) from a batch-first RNN on right-padded input; lengths: (B,) true lengths.
    Returns (B, H): for each sequence the output at its last real step, lengths[b] - 1."""
    idx = torch.as_tensor(lengths, device=outputs.device).long() - 1
    return outputs[torch.arange(outputs.shape[0]), idx]
```

## Complexity

O(B · H): one gather, no recurrence.

## Another way

`pack_padded_sequence(x, lengths, batch_first=True, enforce_sorted=False)` makes the RNN skip the pads entirely, and its `h_n` is the
correct final state for every layer (and the right one for the backward direction of a bidirectional RNN, where "the last real output"
is not enough: the backward direction's final state sits at step 0). `torch.gather(outputs, 1, idx.view(B, 1, 1).expand(B, 1, H))`
is the same gather written out.
