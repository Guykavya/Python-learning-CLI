## Approach

The head is the only task-specific part, so it is replaced by a freshly initialised `Linear` with as many outputs as the new task has
classes; its input size is whatever the extractor produces, read from the old layer. Freezing is a flag on the parameters: autograd stops
computing their gradients, and an optimiser built on the trainable parameters never sees them. Batch norm needs more: its running mean and
variance are **buffers** that train mode updates on every forward pass, so a frozen extractor must keep those layers in eval mode.
`model.train()` switches every module to train mode, so the batch-norm layers are switched back after it, on every epoch.

## Code

```python
from torch import nn


def freeze_features(model):
    for p in model.features.parameters():
        p.requires_grad = False
    return model


def adapt(model, n_classes, freeze):
    model.head[-1] = nn.Linear(model.head[-1].in_features, n_classes)
    if freeze:
        freeze_features(model)
    return model


def train_mode(model, bn_fixed):
    model.train()
    if bn_fixed:
        for m in model.modules():
            if isinstance(m, nn.modules.batchnorm._BatchNorm):
                m.eval()
```

## Complexity

One pass over the modules and parameters: O(number of layers + number of parameter tensors).

## Another way

`model.features.requires_grad_(False)` freezes in one call. For torchvision's ResNets the head is `model.fc`, not `model.head[-1]`
(section 8.7). Instead of `train_mode`, override the model's `train()` method so that it always keeps frozen batch norms in eval mode; then
no training loop can forget it.
