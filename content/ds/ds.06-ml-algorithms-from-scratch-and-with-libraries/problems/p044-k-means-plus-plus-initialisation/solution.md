## Approach

Points far from every chosen centre are likely to belong to a cluster that has no centre yet; squaring the distance makes them much more
likely to be picked. It is still random, so an unlucky draw can happen (1 of 50 here), which is why scikit-learn combines k-means++ with
several restarts (`n_init`).

## Code

```python
import numpy as np


def kmeans_pp(X, k, seed):
    X = np.asarray(X, float)
    r = np.random.default_rng(seed)
    centres = [X[r.integers(len(X))]]
    for _ in range(k - 1):
        C = np.array(centres)
        d2 = np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ C.T + (C ** 2).sum(1)[None, :], 0).min(1)
        centres.append(X[r.choice(len(X), p=d2 / d2.sum())])
    return np.array(centres)
```

## Cost

`O(n·k²·d)` as written (all distances recomputed each round); keeping a running minimum makes it `O(n·k·d)`.

## Another way

scikit-learn's `kmeans_plusplus` adds "greedy" trials: at each step it draws several candidates and keeps the one that lowers the inertia
most. Our random stream is not scikit-learn's, so the centres cannot match exactly; only properties (data points, spread) can be tested.
