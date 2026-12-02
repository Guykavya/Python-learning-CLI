## Hint 1

Moons: the clusters are curved but dense and separated by a gap, so think "connected dense regions". Unequal: one cluster is small and
tight, the other big and loose; k-means puts its boundary halfway between the centres, which cuts the big cluster. Which model lets each
cluster have its own spread?

## Hint 2

```text
blobs   -> KMeans(n_clusters=3, n_init=10, random_state=0)
moons   -> DBSCAN(eps=0.2, min_samples=5)            (eps from the chapter's k-distance percentiles)
unequal -> GaussianMixture(n_components=2, random_state=0)
```
