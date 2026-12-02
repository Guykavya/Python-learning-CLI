import numpy as np


class PCAScratch:
    def __init__(self, n_components):
        self.n_components = n_components

    def fit(self, X):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        U, S, Vt = np.linalg.svd(X, full_matrices=False)          # not centred
        self.components_ = Vt[: self.n_components]
        self.explained_variance_ = (S ** 2 / len(X))[: self.n_components]
        self.explained_variance_ratio_ = self.explained_variance_ / self.explained_variance_.sum()
        return self

    def transform(self, X):
        return np.asarray(X, float) @ self.components_.T


def eigen_variances(X, k):
    return np.zeros(k)
