# k-means estimator class

Chapter sections 10.1, 10.2 and 13.2. Combine Lloyd's algorithm (p043) and k-means++ (p044) with **restarts** into a scikit-learn clusterer.

`KMeans(n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0)`, inheriting `ClusterMixin` then `BaseEstimator`:

- If `init` is an array: one run of Lloyd's algorithm from those centres (`n_init` is ignored).
- If `init == "k-means++"`: `r = np.random.default_rng(seed)`; run `n_init` times, each from new k-means++ centres drawn from `r`, and keep
  the run with the **lowest inertia**.
- `fit(X)` sets `cluster_centers_`, `labels_`, `inertia_`, `n_iter_` (of the kept run) and returns `self`. `fit_predict` then comes from
  `ClusterMixin`.
- `predict(X)`: the nearest centre for new rows.

The tests: from given centres, the same labels and centres as `sklearn.cluster.KMeans(init=centres, n_init=1, algorithm="lloyd", tol=0)`; with
k-means++ and 10 restarts, an inertia within 1% of `sklearn.cluster.KMeans(n_clusters, n_init=10, random_state=0)` on three blob datasets
(measured while writing this problem: within 0.2%; single starts were up to 32% worse).

## Example

```text
X, _ = make_blobs(500, centers=5, cluster_std=1.5, random_state=1)
KMeans(5, n_init=10, seed=0).fit(X).inertia_      ->  about 1761.6 (scikit-learn's best of 10: 1761.6)
```
