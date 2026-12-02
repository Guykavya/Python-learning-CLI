## Approach

Average linkage has the "Lance-Williams" property: the distance from a merged cluster to any other cluster follows from the two old
distances and the sizes, so the point distances never need to be recomputed. Writing the merges in SciPy's format makes them directly
comparable (and usable with `dendrogram` or `fcluster`).

## Code

See `reference.py` of this problem: `agglomerative_average` keeps `dist`, `size` and `active`, and appends `[a, b, h, size]` per merge;
`cut` replays the first `n − k` merges and labels the groups that remain.

## Cost

Finding the closest pair scans all active pairs each step: `O(n³)` overall, fine for 30 or 60 points, hopeless for 60,000. SciPy uses faster
algorithms, but the `n²` memory for the distances still limits hierarchical clustering to tens of thousands of points.

## Another way

`scipy.cluster.hierarchy.linkage(X, "average")` then `fcluster(Z, k, "maxclust")`, or `sklearn.cluster.AgglomerativeClustering(n_clusters=k,
linkage="average")`; the chapter checked that both give the same 3 clusters (adjusted Rand index 1.0).
