# k-means++ initialisation

Chapter section 10.2. A bad start gives a bad local minimum. **k-means++** spreads the starting centres out:

1. the first centre is a data point chosen uniformly at random;
2. each next centre is a data point chosen with probability **proportional to its squared distance** to the nearest centre chosen so far.

Write `kmeans_pp(X, k, seed)` returning a `(k, d)` array of centres. Use one `r = np.random.default_rng(seed)`:
`r.integers(len(X))` for the first, `r.choice(len(X), p=d2 / d2.sum())` for the others.

Because a point already chosen has squared distance 0, it can never be chosen again. The tests check that the centres are data points, that the
same seed gives the same centres, a small case where the answer is forced, and a **statistical** property: on four well-separated blobs, each
blob gets its own centre in at least 45 of 50 seeds (the reference got 49 of 50; a purely random pick of 4 points managed 5 of 50).

## Example

```text
X = [[0, 0], [0, 0], [0, 0], [10, 0]], k = 2   ->   one centre at (0, 0) and one at (10, 0), whatever the seed
```
