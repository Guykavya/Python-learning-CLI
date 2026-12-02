## Hint 1

Use the squared-distance table of p013 on `Z` against itself. How do you stop a point from being its own nearest neighbour? (Its distance
to itself is 0.)

## Hint 2

```text
knn: d2 = sq_dist(Z, Z); fill_diagonal(d2, inf); argsort(d2, axis=1)[:, :k]
preservation: a = knn(X, k); b = knn(Y, k); mean over i of len(set(a[i]) & set(b[i])) / k
gap_ratio: centroids cA, cB, cC; |cA - cB| / |cA - cC|
```
