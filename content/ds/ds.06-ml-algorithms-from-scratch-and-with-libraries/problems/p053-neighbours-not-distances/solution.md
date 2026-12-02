## Approach

Two questions about an embedding: does each point keep its neighbours (local structure), and do the gaps between groups keep their
proportions (global structure)? t-SNE is built for the first: its objective only punishes putting true neighbours far apart.

## Code

```python
import numpy as np


def knn_indices(Z, k):
    Z = np.asarray(Z, float)
    d2 = np.maximum((Z ** 2).sum(1)[:, None] - 2 * Z @ Z.T + (Z ** 2).sum(1)[None, :], 0)
    np.fill_diagonal(d2, np.inf)
    return np.argsort(d2, axis=1, kind="stable")[:, :k]


def neighbour_preservation(X, Y, k):
    a, b = knn_indices(X, k), knn_indices(Y, k)
    return float(np.mean([len(set(a[i]) & set(b[i])) / k for i in range(len(a))]))


def gap_ratio(Y, groups):
    Y, groups = np.asarray(Y, float), np.asarray(groups)
    c = {g: Y[groups == g].mean(0) for g in "ABC"}
    return float(np.linalg.norm(c["A"] - c["B"]) / np.linalg.norm(c["A"] - c["C"]))
```

## Cost

`O(n²)` distances; fine for a few thousand points.

## Another way

`sklearn.manifold.trustworthiness(X, Y, n_neighbors=k)` is the standard neighbourhood score (it also penalises *false* neighbours by how far
they really are); the chapter measured 0.911 for t-SNE against 0.839 for PCA, while PCA kept the rank order of all distances far better (0.974
against 0.780). 0.44 may look low: inside a cluster of 100 similar points the exact 10 nearest are partly arbitrary; what matters is the
contrast with 0.03.
