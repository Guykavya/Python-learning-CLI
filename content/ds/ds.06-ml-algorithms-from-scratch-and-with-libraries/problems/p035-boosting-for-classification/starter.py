import numpy as np
from scipy import special
from sklearn.tree import DecisionTreeRegressor


class BoostClassifierScratch:
    def __init__(self, n_estimators=50, learning_rate=0.1, max_depth=3, min_samples_leaf=1):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        p = np.mean(y)
        self.init_ = float(np.log(p / (1 - p)))
        self.stages_ = []
        return self

    def decision_function(self, X):
        return np.full(len(X), self.init_)

    def predict_proba(self, X):
        p = special.expit(self.decision_function(X))
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self.decision_function(X) > 0).astype(int)
