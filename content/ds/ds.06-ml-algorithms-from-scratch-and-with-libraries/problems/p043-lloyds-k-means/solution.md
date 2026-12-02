## Approach

Each step can only lower the inertia: assigning to the nearest centre cannot increase any point's distance, and the mean is the point that
minimises the squared distances of a group. So the loop stops, at a **local** minimum that depends on the start. From the same start,
scikit-learn's Lloyd algorithm takes the same deterministic steps.

## Code

```python
import numpy as np


def _sq_dist(A, B):
    return np.maximum((A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :], 0)


def kmeans_lloyd(X, init_centres, max_iter=300):
    X = np.asarray(X, float)
    C = np.array(init_centres, dtype=float, copy=True)
    n_iter = 0
    for n_iter in range(1, max_iter + 1):
        labels = np.argmin(_sq_dist(X, C), axis=1)
        new_C = np.array([X[labels == k].mean(0) if np.any(labels == k) else C[k] for k in range(len(C))])
        if np.array_equal(new_C, C):
            break
        C = new_C
    inertia = float(((X - C[labels]) ** 2).sum())
    return labels, C, inertia, n_iter
```

## Cost

`O(n·k·d)` per iteration.

## Another way

scikit-learn's default `tol=1e-4` stops when the centres move by less than a small amount relative to the data's variance: faster, and the
answer differs only in the last digits. Its handling of an **empty** cluster also differs (it moves the centre to a far-away point); the tests
avoid empty clusters.
