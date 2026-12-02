# Where k-means fails

Chapter sections 10.3 to 10.5. Every clustering algorithm encodes a belief about what a cluster is. k-means believes in round clusters of
similar size, split halfway between centres. Here are three datasets; for each, choose (and configure) an algorithm that recovers the true
groups.

Write `best_algorithm(name)` that returns a **new, unfitted** scikit-learn clusterer for `name` in `"blobs"`, `"moons"`, `"unequal"`. The test calls
`model.fit_predict(X)` and requires an adjusted Rand index of at least 0.9 against the true groups on three seeds.

You may use anything from the chapter (`KMeans`, `DBSCAN`, `AgglomerativeClustering` with any linkage, `HDBSCAN`) and also
`sklearn.mixture.GaussianMixture`: a "soft" k-means that gives every cluster its own **size, spread and shape** (the "mixture model" of the
chapter's trap table). It also has `fit_predict`.

```python
def blobs(seed):
    return make_blobs(400, centers=[[0, 0], [6, 0], [3, 5]], cluster_std=1.0, random_state=seed)

def moons(seed):
    return make_moons(400, noise=0.06, random_state=seed)

def unequal(seed):                       # a small tight group next to a big loose one
    r = np.random.default_rng(seed)
    X = np.vstack([r.normal([0, 0], 0.25, (60, 2)), r.normal([3.5, 0], 1.2, (340, 2))])
    return X, np.repeat([0, 1], [60, 340])
```

Measured while writing this problem: `KMeans` scores about 0.27 on the moons and 0.36 to 0.46 on the unequal data.

## Example

```text
best_algorithm("blobs")   ->  KMeans(n_clusters=3, n_init=10, random_state=0)      (unfitted)
```
