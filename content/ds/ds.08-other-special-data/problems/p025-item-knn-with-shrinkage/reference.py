import numpy as np


class ItemKNN:
    def __init__(self, k=30, shrinkage=10):
        self.k, self.shrinkage = k, shrinkage

    def fit(self, train, n_users, n_items, base):
        u = train["user"].to_numpy()
        i = train["item"].to_numpy()
        res = train["rating"].to_numpy(dtype=float) - base.predict_pairs(u, i)
        Rc = np.zeros((n_users, n_items))
        Rc[u, i] = res
        seen = np.zeros((n_users, n_items))
        seen[u, i] = 1.0
        norms = np.linalg.norm(Rc, axis=0).clip(1e-12)
        S = (Rc.T @ Rc) / np.outer(norms, norms)
        np.fill_diagonal(S, 0.0)
        co = seen.T @ seen
        S = S * co / (co + self.shrinkage)
        drop = np.argsort(-np.abs(S), axis=1, kind="stable")[:, self.k:]
        np.put_along_axis(S, drop, 0.0, axis=1)
        self.base_, self.S_, self.Rc_, self.seen_ = base, S, Rc, seen > 0
        return self

    def predict_pairs(self, u, i):
        u, i = np.asarray(u), np.asarray(i)
        num = np.einsum("nj,nj->n", self.Rc_[u], self.S_[i])
        den = np.einsum("nj,nj->n", (self.Rc_[u] != 0).astype(float), np.abs(self.S_[i]))
        return np.clip(self.base_.predict_pairs(u, i) + num / np.maximum(den, 1e-9), 1, 5)

    def score_matrix(self):
        return np.maximum(self.Rc_, 0) @ np.maximum(self.S_, 0)

    def recommend(self, users, k):
        scores = self.score_matrix()
        out = []
        for u in np.asarray(users):
            s = np.where(self.seen_[u], -np.inf, scores[u])
            out.append(np.argsort(-s, kind="stable")[:k])
        return np.array(out, dtype=int)
