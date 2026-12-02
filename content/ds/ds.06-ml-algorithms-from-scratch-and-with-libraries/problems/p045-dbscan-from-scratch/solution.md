## Approach

Core points spread a cluster; border points receive a label but do not spread it. Noise is whatever no core point reaches. The visiting
order only matters for border points within reach of two clusters, and copying scikit-learn's order (by index, depth-first stack) makes even
those identical.

## Code

```python
import numpy as np


def dbscan_scratch(X, eps, min_samples):
    X = np.asarray(X, float)
    d2 = np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ X.T + (X ** 2).sum(1)[None, :], 0)
    neigh = [np.flatnonzero(row <= eps * eps) for row in d2]
    core = np.array([len(nb) >= min_samples for nb in neigh])
    labels = np.full(len(X), -1)
    label = 0
    for i in range(len(X)):
        if labels[i] != -1 or not core[i]:
            continue
        stack = [i]
        while stack:
            p = stack.pop()
            if labels[p] == -1:
                labels[p] = label
                if core[p]:
                    stack.extend(v for v in neigh[p] if labels[v] == -1)
        label += 1
    return labels, core
```

## Cost

`O(n²)` time and memory for the distance table here; scikit-learn uses a tree to find neighbours, which is much faster in low dimensions.

## Another way

`HDBSCAN` (also in scikit-learn) runs DBSCAN over all values of `eps` at once and keeps the clusters that persist, which handles clusters of
different density, the main weakness of one global `eps`.
