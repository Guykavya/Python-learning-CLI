import numpy as np


class PCAScratch:
    def __init__(self, n_components):
        self.n_components = n_components

    def fit(self, X):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        _, S, Vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        signs = np.sign(Vt[np.arange(len(Vt)), np.argmax(np.abs(Vt), axis=1)])
        Vt = Vt * signs[:, None]
        var = S ** 2 / (len(X) - 1)
        k = self.n_components
        self.components_ = Vt[:k]
        self.explained_variance_ = var[:k]
        self.explained_variance_ratio_ = (var / var.sum())[:k]
        return self

    def transform(self, X):
        return (np.asarray(X, float) - self.mean_) @ self.components_.T


def eigen_variances(X, k):
    X = np.asarray(X, float)
    return np.sort(np.linalg.eigvalsh(np.cov(X, rowvar=False)))[::-1][:k]
