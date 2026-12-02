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
