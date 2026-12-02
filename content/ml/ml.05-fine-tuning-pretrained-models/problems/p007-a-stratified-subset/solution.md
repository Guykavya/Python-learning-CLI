## Approach

Sample each class separately, in proportion to its size, with one seeded generator. Sorting the result makes it easy to compare and
keeps the original order of the data (which no longer matters, because the training loop shuffles).

## Code

```python
import numpy as np


def stratified_subset(y, n, seed=0):
    y = np.asarray(y)
    if not 1 <= n <= len(y):
        raise ValueError(f"n must be between 1 and {len(y)}, got {n}")
    rng = np.random.default_rng(seed)
    chosen = []
    for c in np.unique(y):
        idx = np.where(y == c)[0]
        k = min(len(idx), max(1, round(n * len(idx) / len(y))))
        chosen += rng.choice(idx, k, replace=False).tolist()
    return np.array(sorted(chosen))
```

## Complexity

`O(len(y) · number of classes)` for the `np.where` calls; fine for any text-classification set.

## Another way

`sklearn.model_selection.train_test_split(np.arange(len(y)), train_size=n, stratify=y, random_state=seed)` does the same with exact
totals. `datasets` has `train_test_split(..., stratify_by_column="label")`.
