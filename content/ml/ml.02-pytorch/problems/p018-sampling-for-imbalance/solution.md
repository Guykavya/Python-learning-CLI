## Approach

If class `c` has `n_c` examples and each gets weight `1 / n_c`, the class's total weight is `1`, the same for every class. The sampler
draws index `i` with probability `w_i / sum(w)`, so each class is drawn with probability `1 / C`. Indexing the per-class vector with
`y` spreads it to the examples. Replacement is needed, because a rare class must be drawn more often than it has examples.

## Code

```python
import torch
from torch.utils.data import WeightedRandomSampler


def balanced_weights(y):
    counts = torch.bincount(y).float()
    return 1.0 / counts[y]


def balanced_sampler(y, num_samples, seed):
    g = torch.Generator().manual_seed(seed)
    return WeightedRandomSampler(balanced_weights(y), num_samples, replacement=True, generator=g)
```

## Cost

O(N) for the weights; O(num_samples) per epoch for the draws (plus the sampler's internal setup).

## Another way

Weight the **loss** instead of the sampling: `nn.CrossEntropyLoss(weight=1 / counts)` (or `pos_weight` for BCE). Every example is seen
once per epoch and rare ones count more. Oversampling shows the model more varied batches of the rare class, but repeats the same
few examples, which can overfit them; augmentation helps there. Both change the predicted probabilities: a model trained on balanced
draws over-predicts the rare class at the true 10% base rate, so recalibrate or move the threshold (ds.04).
