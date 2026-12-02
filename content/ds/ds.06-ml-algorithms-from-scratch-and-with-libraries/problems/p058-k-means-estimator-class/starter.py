import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin


class KMeans(ClusterMixin, BaseEstimator):
    def __init__(self, n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0):
        self.n_clusters = n_clusters
        self.init = init
        self.n_init = n_init
        self.max_iter = max_iter
        self.seed = seed

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        self.cluster_centers_ = X[: self.n_clusters]
        self.labels_ = np.zeros(len(X), dtype=int)
        self.inertia_ = float("inf")
        self.n_iter_ = 0
        return self

    def predict(self, X):
        return np.zeros(len(X), dtype=int)
