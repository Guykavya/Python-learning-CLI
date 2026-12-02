import numpy as np


class ForestScratch:
    def __init__(self, n_trees=25, max_features="sqrt", seed=0, make_tree=None):
        self.n_trees = n_trees
        self.max_features = max_features
        self.seed = seed
        self.make_tree = make_tree

    def fit(self, X, y):
        X, y = np.asarray(X), np.asarray(y)
        r = np.random.default_rng(self.seed)
        n, d = X.shape
        mf = int(np.sqrt(d)) if self.max_features == "sqrt" else self.max_features
        self.classes_ = np.unique(y)
        self.trees_, self.oob_masks_ = [], []
        for _ in range(self.n_trees):
            boot = r.integers(0, n, n)
            oob = np.ones(n, dtype=bool)
            oob[boot] = False
            tree = self.make_tree(mf, int(r.integers(2 ** 31))).fit(X[boot], y[boot])
            self.trees_.append(tree)
            self.oob_masks_.append(oob)
        return self

    def _tree_proba(self, tree, X):
        full = np.zeros((len(X), len(self.classes_)))
        full[:, np.searchsorted(self.classes_, tree.classes_)] = tree.predict_proba(X)
        return full

    def predict_proba(self, X):
        return np.mean([self._tree_proba(t, X) for t in self.trees_], axis=0)

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def oob_score(self, X, y):
        X, y = np.asarray(X), np.asarray(y)
        acc = np.zeros((len(X), len(self.classes_)))
        cnt = np.zeros(len(X))
        for tree, oob in zip(self.trees_, self.oob_masks_):
            if oob.any():
                acc[oob] += self._tree_proba(tree, X[oob])
                cnt[oob] += 1
        seen = cnt > 0
        return float(np.mean(self.classes_[np.argmax(acc[seen], axis=1)] == y[seen]))
