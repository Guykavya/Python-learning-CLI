## Approach

Validate before computing. Each loss has a convention: cross-entropy takes `(N, C)` raw logits and `(N,)` **long** class indices;
BCE-with-logits and MSE take a target of **exactly** the logits' shape. PyTorch would happily broadcast `(N, 1)` against `(N,)` into an
`(N, N)` matrix (a warning at most), so the function refuses it with a message that names both shapes. Conversions (`long`, float) are
safe; reshaping for the caller is not, because a wrong reshape hides a real bug upstream.

## Code

```python
import torch
import torch.nn.functional as F


def loss_for(task, logits, target):
    if task == "multiclass":
        if logits.dim() != 2:
            raise ValueError(f"multiclass logits must be (N, C), got shape {tuple(logits.shape)}")
        if target.dim() != 1 or len(target) != len(logits):
            raise ValueError(f"multiclass target must be (N,) = ({len(logits)},), got {tuple(target.shape)} for logits {tuple(logits.shape)}")
        if target.is_floating_point():
            raise ValueError(f"multiclass target must hold integer class indices, got dtype {target.dtype}")
        return F.cross_entropy(logits, target.long())
    if task in ("binary", "regression"):
        if target.shape != logits.shape:
            raise ValueError(f"{task} target shape {tuple(target.shape)} differs from logits shape {tuple(logits.shape)}")
        if task == "binary":
            return F.binary_cross_entropy_with_logits(logits, target.to(logits.dtype))
        return F.mse_loss(logits, target.to(logits.dtype))
    raise ValueError(f"unknown task {task!r}: use 'multiclass', 'binary' or 'regression'")
```

## Cost

O(N · C): one pass over the logits. The checks are free.

## Another way

A dict of loss modules (`{"multiclass": nn.CrossEntropyLoss(), ...}`) plus a separate `check_shapes` function. Note that
`F.cross_entropy` also accepts **float** targets of shape `(N, C)` (class probabilities, for label smoothing or distillation); this
function refuses float targets on purpose, because in an ordinary classifier they are usually a mistake.
