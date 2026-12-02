## Approach

`permute` reorders the axes without copying data; dividing by 255 turns the integers into floats in `[0, 1]` (and `.float()` first,
because integer division of a `uint8` tensor would give integers). Per-channel statistics reduce over the batch and both spatial axes,
keeping the channel axis. Broadcasting does the per-channel arithmetic once the `(C,)` vectors have the shape `(1, C, 1, 1)`. The
statistics are a part of the model: they are computed on the training data and then applied, unchanged, to every other split.

## Code

```python
import torch


def to_nchw(batch):
    return batch.permute(0, 3, 1, 2).float() / 255.0


def channel_stats(x):
    return x.mean(dim=(0, 2, 3)), x.std(dim=(0, 2, 3), correction=0)


def normalise(x, mean, std):
    return (x - mean.view(1, -1, 1, 1)) / std.view(1, -1, 1, 1)


def prepare(train_u8, val_u8):
    train, val = to_nchw(train_u8), to_nchw(val_u8)
    mean, std = channel_stats(train)                 # training images only
    return normalise(train, mean, std), normalise(val, mean, std), mean, std
```

## Complexity

Every function is one pass over the `N·C·H·W` numbers: O(N·C·H·W) time; `normalise` and `to_nchw` make one new tensor of that size.

## Another way

Store the statistics with the model (as torchvision's `Normalize` or the chapter's artefact in section 9.7 do) so prediction code can
never use different ones. For a pretrained network, skip `channel_stats` and use the statistics it was trained with (section 1.2).
