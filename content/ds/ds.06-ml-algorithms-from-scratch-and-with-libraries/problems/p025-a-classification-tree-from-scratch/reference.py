import numpy as np


class TreeScratch:
    def __init__(self, max_depth=None, min_samples_leaf=1):
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        self.X_ = np.asarray(X, dtype=np.float32)
        self.classes_, y_enc = np.unique(y, return_inverse=True)
        self.Y_ = np.eye(len(self.classes_))[y_enc]
        self.nodes_ = []
        self._grow(np.arange(len(self.X_)), 0)
        return self

    def _best_split(self, idx):
        X, Y = self.X_[idx], self.Y_[idx]
        n = len(idx)
        tot = Y.sum(0)
        parent = 1 - np.sum((tot / n) ** 2)
        best = (None, None, -np.inf)
        m = self.min_samples_leaf
        for f in range(X.shape[1]):
            order = np.argsort(X[:, f], kind="stable")
            xs = X[order, f]
            cs = np.cumsum(Y[order], axis=0)[:-1]
            nl = np.arange(1, n, dtype=float)
            nr = n - nl
            valid = (xs[1:] > xs[:-1] + 1e-7) & (nl >= m) & (nr >= m)
            if not valid.any():
                continue
            g_l = 1 - np.sum((cs / nl[:, None]) ** 2, axis=1)
            g_r = 1 - np.sum(((tot - cs) / nr[:, None]) ** 2, axis=1)
            gain = parent - (nl * g_l + nr * g_r) / n
            gain[~valid] = -np.inf
            i = int(np.argmax(gain))
            if gain[i] > best[2] + 1e-12:
                best = (f, float(xs[i]) / 2.0 + float(xs[i + 1]) / 2.0, float(gain[i]))
        return best

    def _grow(self, idx, depth):
        node_id = len(self.nodes_)
        Y = self.Y_[idx]
        node = {"value": Y.mean(0), "feature": None, "threshold": None, "left": None, "right": None}
        self.nodes_.append(node)
        if (np.allclose(Y, Y[0]) or (self.max_depth is not None and depth >= self.max_depth)
                or len(idx) < 2 * self.min_samples_leaf):
            return node_id
        f, thr, _ = self._best_split(idx)
        if f is None:
            return node_id
        go_left = self.X_[idx, f] <= thr
        node.update(feature=f, threshold=thr)
        node["left"] = self._grow(idx[go_left], depth + 1)
        node["right"] = self._grow(idx[~go_left], depth + 1)
        return node_id

    def predict_proba(self, X):
        X = np.asarray(X, dtype=np.float32)
        out = []
        for row in X:
            i = 0
            while self.nodes_[i]["feature"] is not None:
                nd = self.nodes_[i]
                i = nd["left"] if row[nd["feature"]] <= nd["threshold"] else nd["right"]
            out.append(self.nodes_[i]["value"])
        return np.array(out)

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def splits(self, i=0):
        nd = self.nodes_[i]
        if nd["feature"] is None:
            return []
        return [(int(nd["feature"]), round(nd["threshold"], 6))] + self.splits(nd["left"]) + self.splits(nd["right"])
