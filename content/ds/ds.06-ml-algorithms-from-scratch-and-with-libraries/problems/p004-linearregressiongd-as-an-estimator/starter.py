import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin


class LinearRegressionGD(RegressorMixin, BaseEstimator):
    def __init__(self, learning_rate=0.1, max_iter=100000, tol=1e-10):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        return self

    def predict(self, X):
        return np.zeros(len(X))
