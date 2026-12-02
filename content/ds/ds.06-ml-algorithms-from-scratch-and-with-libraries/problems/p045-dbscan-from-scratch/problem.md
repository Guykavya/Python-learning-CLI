# DBSCAN from scratch

Chapter section 10.4. DBSCAN calls a cluster a dense region:

- a **core point** has at least `min_samples` points (itself included) within distance `eps` (`≤ eps`);
- core points within `eps` of each other are in the same cluster, and so are the points they reach in a chain;
- a non-core point within `eps` of a core point is a **border point** and joins that core's cluster;
- everything else is **noise**, label `−1`.

Write `dbscan_scratch(X, eps, min_samples)` returning `(labels, core)` where `core` is a boolean array. To reproduce scikit-learn exactly (a
border point near two clusters goes to whichever cluster reaches it first), copy its expansion order: visit the points by index; from each
unlabelled **core** point start a new cluster number and grow it with a **stack** (`list.pop()` from the end): pop a point; if it is
unlabelled, label it, and if it is core, push its unlabelled neighbours (in index order).

The tests require the same core points and the same clustering as `sklearn.cluster.DBSCAN` (adjusted Rand index 1, identical noise).

## Example

```text
X = [[0], [1], [2], [10]], eps = 1.1, min_samples = 3
core = [False, True, False, False]       point 1 has 3 points within 1.1 (0, 1, 2)
labels = [0, 0, 0, -1]                   0 and 2 are border points of point 1's cluster; 10 is noise
```
