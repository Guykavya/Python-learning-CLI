import numpy as np
from sklearn.tree import DecisionTreeRegressor


class BoostScratch:
    def __init__(self, n_estimators=100, learning_rate=0.1, max_depth=3, min_samples_leaf=1):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        self.init_ = float(np.mean(y))
        self.trees_ = []
        return self

    def predict(self, X):
        return np.full(len(X), self.init_)

    def staged_predict(self, X):
        yield self.predict(X)
