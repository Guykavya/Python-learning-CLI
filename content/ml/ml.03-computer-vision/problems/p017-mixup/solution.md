## Approach

One `λ` per batch and one random pairing (a permutation of the batch) are all the randomness mixup needs; the batch is mixed with a
shuffled copy of itself, so no second data loader is needed. Mixing the one-hot labels with the same `λ` gives targets whose rows sum to
1. Because the soft cross-entropy is **linear** in the targets, the loss on the mixed targets equals the mixed losses:
`−Σ (λ·a + (1−λ)·b)·log p = λ·(−Σ a·log p) + (1−λ)·(−Σ b·log p)`. That is the identity the chapter checks, and the reason both ways of
writing mixup are the same.

## Code

```python
import numpy as np
import torch
import torch.nn.functional as F


def mixup(x, y, n_classes, alpha, rng):
    lam = float(rng.beta(alpha, alpha))
    perm = torch.from_numpy(rng.permutation(len(x))).long()
    x_mix = lam * x + (1 - lam) * x[perm]
    oh = F.one_hot(y, n_classes).to(x.dtype if x.is_floating_point() else torch.float32)
    y_soft = lam * oh + (1 - lam) * oh[perm]
    return x_mix, y_soft, lam, perm


def soft_cross_entropy(logits, targets):
    return -(targets * F.log_softmax(logits, dim=1)).sum(dim=1).mean()
```

## Complexity

O(N · D) for the mixing and O(N · C) for the targets and the loss.

## Another way

`F.cross_entropy(logits, y_soft)` accepts probability targets directly (PyTorch 1.10+), and `λ·F.cross_entropy(out, y_a) + (1 −
λ)·F.cross_entropy(out, y_b)` avoids building the soft targets at all; the chapter's `fit` does it that way. **CutMix** pastes a
rectangle of image b into image a instead of blending, and sets `λ` to the area fraction.
