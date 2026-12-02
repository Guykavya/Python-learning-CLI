## Approach

k-means only finds a local minimum, which depends on the start. k-means++ makes good starts likely; restarts make a bad one harmless,
because the run with the lowest inertia is kept. That is exactly what `n_init` does in scikit-learn.

## Code

```python
import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin


def _sq_dist(A, B):
    return np.maximum((A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :], 0)


class KMeans(ClusterMixin, BaseEstimator):
    """Lloyd's algorithm from given centres, or k-means++ with n_init restarts (lowest inertia wins)."""

    def __init__(self, n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0):
        self.n_clusters = n_clusters
        self.init = init
        self.n_init = n_init
        self.max_iter = max_iter
        self.seed = seed

    def _plusplus(self, X, r):
        C = [X[r.integers(len(X))]]
        for _ in range(self.n_clusters - 1):
            d2 = _sq_dist(X, np.array(C)).min(1)
            C.append(X[r.choice(len(X), p=d2 / d2.sum())])
        return np.array(C)

    def _lloyd(self, X, C):
        n_iter = 0
        for n_iter in range(1, self.max_iter + 1):
            labels = np.argmin(_sq_dist(X, C), axis=1)
            new_C = np.array([X[labels == k].mean(0) if np.any(labels == k) else C[k] for k in range(len(C))])
            if np.array_equal(new_C, C):
                break
            C = new_C
        return labels, C, float(((X - C[labels]) ** 2).sum()), n_iter

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        if isinstance(self.init, str):
            r = np.random.default_rng(self.seed)
            starts = [self._plusplus(X, r) for _ in range(self.n_init)]
        else:
            starts = [np.array(self.init, dtype=float, copy=True)]
        best = None
        for C0 in starts:
            run = self._lloyd(X, C0)
            if best is None or run[2] < best[2]:
                best = run
        self.labels_, self.cluster_centers_, self.inertia_, self.n_iter_ = best
        return self

    def predict(self, X):
        return np.argmin(_sq_dist(np.asarray(X, float), self.cluster_centers_), axis=1)
```

## Cost

`n_init` times the cost of one Lloyd run, `O(n·k·d)` per iteration.

## Another way

scikit-learn uses Elkan's algorithm or a chunked Lloyd with a tolerance, and "greedy" k-means++; on large data `MiniBatchKMeans` updates the
centres from small random batches.
