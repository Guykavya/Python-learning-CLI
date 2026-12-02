# Average-linkage clustering

Chapter section 10.5. Agglomerative clustering starts with every point as its own cluster and repeatedly **merges the two closest clusters**.
With **average** linkage the distance between clusters `A` and `B` is the mean of all pairwise point distances, and after merging `A` and `B`
into a new cluster the distance to any other cluster `C` is the size-weighted mean

```text
d(A∪B, C) = (|A| · d(A, C) + |B| · d(B, C)) / (|A| + |B|)
```

Write two functions:

1. `agglomerative_average(X)` returns an `(n − 1, 4)` float array in **SciPy's linkage format**: row `i` is `[a, b, height, size]` where `a < b`
   are the ids of the merged clusters (points are `0 … n−1`, the cluster made by row `i` gets id `n + i`), `height` is their distance and
   `size` the number of points in the new cluster. At each step merge the pair with the smallest distance.
2. `cut(merges, n, k)` returns a label array (`0 … k−1`, any numbering) for the `k` clusters left when you **undo the last `k − 1` merges**.

The tests compare with `scipy.cluster.hierarchy.linkage(X, method="average")` (heights to 1e-9, same pairs and sizes) for `n ≤ 30` points
without distance ties, and `cut` with `fcluster(Z, k, criterion="maxclust")` (adjusted Rand index 1).

## Example

```text
X = [[0], [1], [5]]   ->   [[0, 1, 1.0, 2],      merge points 0 and 1 at distance 1 into cluster 3
                            [2, 3, 4.5, 3]]      d(3, 2) = (1·5 + 1·4)/2 = 4.5
cut(that, 3, 2)       ->   e.g. [0, 0, 1]
```
