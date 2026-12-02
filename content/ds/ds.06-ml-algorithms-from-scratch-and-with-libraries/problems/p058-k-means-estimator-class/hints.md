## Hint 1

Split the work: one method draws k-means++ centres from a generator you pass in, one runs Lloyd's algorithm from given centres and returns
`(labels, centres, inertia, n_iter)`, and `fit` loops over the starts and keeps the run with the smallest inertia.

## Hint 2

```text
fit: if init is a string: r = default_rng(seed); starts = [plusplus(X, r) for _ in range(n_init)]
     else: starts = [copy of init]
     best = min over starts of lloyd(X, start), by inertia
     labels_, cluster_centers_, inertia_, n_iter_ = best
predict: argmin(sq_dist(X, cluster_centers_), axis=1)
```
