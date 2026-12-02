import numpy as np


class ForestScratch:
    def __init__(self, n_trees=25, max_features="sqrt", seed=0, make_tree=None):
        self.n_trees = n_trees
        self.max_features = max_features
        self.seed = seed
        self.make_tree = make_tree

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.trees_ = [self.make_tree(X.shape[1], 0).fit(X, y)]
        return self

    def predict_proba(self, X):
        return self.trees_[0].predict_proba(X)

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def oob_score(self, X, y):
        return 0.0
