import numpy as np
from scipy import special
from sklearn.base import BaseEstimator, ClassifierMixin


class LogisticRegressionNewton(ClassifierMixin, BaseEstimator):
    def __init__(self, C=1.0, max_iter=50, tol=1e-10):
        self.C = C
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.coef_ = np.zeros((1, np.shape(X)[1]))
        self.intercept_ = np.zeros(1)
        return self

    def decision_function(self, X):
        return np.asarray(X, float) @ self.coef_[0] + self.intercept_[0]

    def predict_proba(self, X):
        p = special.expit(self.decision_function(X))
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return self.classes_[(self.decision_function(X) > 0).astype(int)]
