import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class PCA(TransformerMixin, BaseEstimator):
    def __init__(self, n_components=2):
        self.n_components = n_components

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        _, S, Vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        k = int(self.n_components)
        self.n_components_ = k
        self.components_ = Vt[:k]
        self.explained_variance_ = (S ** 2 / (len(X) - 1))[:k]
        self.explained_variance_ratio_ = self.explained_variance_ / self.explained_variance_.sum()
        self.all_variances_ = S ** 2 / (len(X) - 1)
        return self

    def transform(self, X):
        return (np.asarray(X, float) - self.mean_) @ self.components_.T

    def inverse_transform(self, Z):
        return np.asarray(Z, float) @ self.components_
