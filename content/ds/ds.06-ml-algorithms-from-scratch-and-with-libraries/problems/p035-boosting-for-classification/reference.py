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
        y = np.asarray(y, float)
        p0 = y.mean()
        self.init_ = float(np.log(p0 / (1 - p0)))
        F = np.full(len(y), self.init_)
        self.stages_ = []
        for _ in range(self.n_estimators):
            p = special.expit(F)
            g = y - p
            tree = DecisionTreeRegressor(max_depth=self.max_depth, min_samples_leaf=self.min_samples_leaf,
                                         random_state=0).fit(X, g)
            leaves = tree.apply(X)
            values = {}
            for leaf in np.unique(leaves):
                rows = leaves == leaf
                values[leaf] = g[rows].sum() / max((p[rows] * (1 - p[rows])).sum(), 1e-300)
            F += self.learning_rate * np.array([values[l] for l in leaves])
            self.stages_.append((tree, values))
        return self

    def decision_function(self, X):
        F = np.full(len(X), self.init_)
        for tree, values in self.stages_:
            F += self.learning_rate * np.array([values[l] for l in tree.apply(X)])
        return F

    def predict_proba(self, X):
        p = special.expit(self.decision_function(X))
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self.decision_function(X) > 0).astype(int)
