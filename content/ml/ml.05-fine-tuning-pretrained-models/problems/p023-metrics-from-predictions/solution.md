## Approach

Everything comes from the confusion matrix. Writing F1 as `2TP / (2TP + FP + FN)` avoids computing precision and recall separately,
so a class that is never predicted (precision 0/0) gives `0 / FN = 0` and only the truly empty case (no true and no predicted
examples) needs a guard.

## Code

```python
import numpy as np


def confusion(y, pred, n_classes):
    cm = np.zeros((n_classes, n_classes), dtype=int)
    np.add.at(cm, (np.asarray(y), np.asarray(pred)), 1)
    return cm


def accuracy(y, pred):
    return float(np.mean(np.asarray(y) == np.asarray(pred)))


def macro_f1(y, pred, n_classes):
    cm = confusion(y, pred, n_classes)
    tp = np.diag(cm)
    fp, fn = cm.sum(0) - tp, cm.sum(1) - tp
    den = 2 * tp + fp + fn
    f1 = np.where(den > 0, 2 * tp / np.maximum(den, 1), 0.0)
    return float(f1.mean())
```

## Complexity

`O(n + k²)` for `n` examples and `k` classes.

## Another way

`sklearn.metrics.f1_score(y, pred, average="macro", labels=range(k), zero_division=0)`. Macro-F1 weighs every class equally, so a rare
class that the model ignores costs a full `1/k`; accuracy would hardly notice it (chapter 7.1, the 95/5 example).
