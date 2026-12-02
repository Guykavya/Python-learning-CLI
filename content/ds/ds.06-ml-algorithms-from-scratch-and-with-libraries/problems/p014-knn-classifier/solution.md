## Approach

All the work happens at prediction time: distances, the `k` smallest, a vote. `np.argmax` returns the first maximum, which reproduces
scikit-learn's rule for tied votes (the first class in sorted order wins).

## Code

```python
import numpy as np


def pairwise_sq_dist(A, B):
    d2 = (A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :]
    return np.maximum(d2, 0)


class KNN:
    def __init__(self, k=5):
        self.k = k

    def fit(self, X, y):
        self.X_, self.y_ = np.asarray(X, float), np.asarray(y)
        self.classes_ = np.unique(self.y_)
        return self

    def _neighbours(self, X):
        d2 = pairwise_sq_dist(np.asarray(X, float), self.X_)
        return np.argsort(d2, axis=1, kind="stable")[:, : self.k]

    def predict_proba(self, X):
        nb = self.y_[self._neighbours(X)]
        return np.stack([(nb == c).mean(1) for c in self.classes_], axis=1)

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]
```

## Cost

Fitting is free; predicting `m` rows costs `O(m·n·d)` for the distances and `O(m·n log n)` for the sort (`np.argpartition` would make it
`O(m·n)`).

## Another way

`KNeighborsClassifier(algorithm="kd_tree")` finds the same neighbours faster on low-dimensional data by skipping far-away regions of a
tree. With **distance ties** (two training rows equally far) libraries may order them differently, so exact matching needs data without
such ties; the cancer measurements are continuous, so ties do not happen here.
