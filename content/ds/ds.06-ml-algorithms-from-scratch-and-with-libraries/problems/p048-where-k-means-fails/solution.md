## Approach

- **Blobs:** round, equal, well separated: exactly k-means' belief.
- **Moons:** curved shapes. k-means' straight boundary cuts each moon in two (about 0.27). DBSCAN follows dense regions along the curve
  (1.0); single linkage also works here.
- **Unequal:** a tight group of 60 next to a loose group of 340. k-means' boundary lies halfway between the centres, so it hands part of the
  loose group to the tight one (0.36 to 0.46). A Gaussian mixture fits a separate variance per cluster and puts the boundary where the two
  densities cross, close to the tight group (about 0.96 to 0.97).

## Code

```python
from sklearn.cluster import DBSCAN, KMeans
from sklearn.mixture import GaussianMixture


def best_algorithm(name):
    if name == "blobs":
        return KMeans(n_clusters=3, n_init=10, random_state=0)
    if name == "moons":
        return DBSCAN(eps=0.2, min_samples=5)
    if name == "unequal":
        return GaussianMixture(n_components=2, random_state=0)
    raise ValueError(f"unknown dataset {name!r}")
```

## Cost

All three are fast on 400 points.

## Another way

Ward linkage also does reasonably on the unequal data (about 0.90 to 0.96 when measured), but sits right at the threshold; DBSCAN struggles there
because one `eps` cannot suit both densities, and `HDBSCAN` is the density-based alternative. With real data you have no labels, so the
choice comes from what a cluster **means** in the problem, checked with plots and stability across seeds and subsamples.
