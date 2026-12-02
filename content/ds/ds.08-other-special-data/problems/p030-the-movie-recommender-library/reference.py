import math

import numpy as np
import pandas as pd


class _Ranker:
    """Shared by all models: recommend() = the k best-scored items the user has not rated (ties: smaller item id)."""

    def _remember(self, train, n_users, n_items):
        self.n_users, self.n_items = n_users, n_items
        self.seen_ = np.zeros((n_users, n_items), dtype=bool)
        self.seen_[train["user"].to_numpy(), train["item"].to_numpy()] = True

    def recommend(self, users, k):
        scores = self.score_matrix()
        out = []
        for u in np.asarray(users):
            s = np.where(self.seen_[u], -np.inf, scores[u])
            out.append(np.argsort(-s, kind="stable")[:k])
        return np.array(out, dtype=int)


class Popularity(_Ranker):
    def fit(self, train, n_users, n_items):
        self._remember(train, n_users, n_items)
        self.count_ = np.bincount(train["item"].to_numpy(), minlength=n_items).astype(float)
        self.mu_ = float(train["rating"].mean())
        return self

    def predict_pairs(self, u, i):
        return np.full(len(u), self.mu_)

    def score_matrix(self):
        return np.tile(self.count_, (self.n_users, 1))


class BiasModel(_Ranker):
    def __init__(self, lam_i=10.0, lam_u=15.0, iters=15):
        self.lam_i, self.lam_u, self.iters = lam_i, lam_u, iters

    def fit(self, train, n_users, n_items):
        self._remember(train, n_users, n_items)
        u, i, r = train["user"].to_numpy(), train["item"].to_numpy(), train["rating"].to_numpy(dtype=float)
        self.mu_ = float(r.mean())
        self.bu_, self.bi_ = np.zeros(n_users), np.zeros(n_items)
        for _ in range(self.iters):
            self.bi_ = np.bincount(i, r - self.mu_ - self.bu_[u], n_items) / (np.bincount(i, minlength=n_items) + self.lam_i)
            self.bu_ = np.bincount(u, r - self.mu_ - self.bi_[i], n_users) / (np.bincount(u, minlength=n_users) + self.lam_u)
        return self

    def predict_pairs(self, u, i):
        return np.clip(self.mu_ + self.bu_[np.asarray(u)] + self.bi_[np.asarray(i)], 1, 5)

    def score_matrix(self):
        return self.mu_ + self.bu_[:, None] + self.bi_[None, :]


class ItemKNN(_Ranker):
    def __init__(self, k=30, shrinkage=10):
        self.k, self.shrinkage = k, shrinkage

    def fit(self, train, n_users, n_items):
        self._remember(train, n_users, n_items)
        self.base_ = BiasModel().fit(train, n_users, n_items)
        u, i = train["user"].to_numpy(), train["item"].to_numpy()
        Rc = np.zeros((n_users, n_items))
        Rc[u, i] = train["rating"].to_numpy(dtype=float) - self.base_.predict_pairs(u, i)
        seen = self.seen_.astype(float)
        norms = np.linalg.norm(Rc, axis=0).clip(1e-12)
        S = (Rc.T @ Rc) / np.outer(norms, norms)
        np.fill_diagonal(S, 0.0)
        co = seen.T @ seen
        S = S * co / (co + self.shrinkage)
        np.put_along_axis(S, np.argsort(-np.abs(S), axis=1, kind="stable")[:, self.k:], 0.0, axis=1)
        self.S_, self.Rc_ = S, Rc
        return self

    def predict_pairs(self, u, i):
        u, i = np.asarray(u), np.asarray(i)
        num = np.einsum("nj,nj->n", self.Rc_[u], self.S_[i])
        den = np.einsum("nj,nj->n", (self.Rc_[u] != 0).astype(float), np.abs(self.S_[i]))
        return np.clip(self.base_.predict_pairs(u, i) + num / np.maximum(den, 1e-9), 1, 5)

    def score_matrix(self):
        return np.maximum(self.Rc_, 0) @ np.maximum(self.S_, 0)


class BiasMF(_Ranker):
    def __init__(self, k=8, lr=0.02, reg=0.05, epochs=30, seed=0):
        self.k, self.lr, self.reg, self.epochs, self.seed = k, lr, reg, epochs, seed

    def fit(self, train, n_users, n_items):
        self._remember(train, n_users, n_items)
        rng = np.random.default_rng(self.seed)
        u, i, y = train["user"].to_numpy(), train["item"].to_numpy(), train["rating"].to_numpy(dtype=float)
        self.mu_ = float(y.mean())
        self.bu_, self.bi_ = np.zeros(n_users), np.zeros(n_items)
        self.P = rng.normal(0, 0.1, (n_users, self.k))
        self.Q = rng.normal(0, 0.1, (n_items, self.k))
        for _ in range(self.epochs):
            for n in rng.permutation(len(y)):
                a, b = u[n], i[n]
                e = y[n] - (self.mu_ + self.bu_[a] + self.bi_[b] + self.P[a] @ self.Q[b])
                self.bu_[a] += self.lr * (e - self.reg * self.bu_[a])
                self.bi_[b] += self.lr * (e - self.reg * self.bi_[b])
                p_old = self.P[a].copy()
                self.P[a] += self.lr * (e * self.Q[b] - self.reg * self.P[a])
                self.Q[b] += self.lr * (e * p_old - self.reg * self.Q[b])
        return self

    def predict_pairs(self, u, i):
        u, i = np.asarray(u), np.asarray(i)
        return np.clip(self.mu_ + self.bu_[u] + self.bi_[i] + np.einsum("nk,nk->n", self.P[u], self.Q[i]), 1, 5)

    def score_matrix(self):
        return self.mu_ + self.bu_[:, None] + self.bi_[None, :] + self.P @ self.Q.T


def _dcg(hits):
    return sum(h / math.log2(p + 2) for p, h in enumerate(hits))


def evaluate(models, train, test, n_users, n_items, k=10):
    relevant = test[test["rating"] >= 4].groupby("user")["item"].apply(set).to_dict()
    users = np.array(sorted(relevant))
    rows = {}
    for name, model in models.items():
        model.fit(train, n_users, n_items)
        pred = model.predict_pairs(test["user"].to_numpy(), test["item"].to_numpy())
        rmse = float(np.sqrt(np.mean((pred - test["rating"].to_numpy(dtype=float)) ** 2)))
        recs = model.recommend(users, k)
        prec, ndcg = [], []
        for n, u in enumerate(users):
            hits = [1 if int(i) in relevant[u] else 0 for i in recs[n]]
            prec.append(sum(hits) / k)
            ideal = _dcg([1] * min(len(relevant[u]), k))
            ndcg.append(_dcg(hits) / ideal)
        rows[name] = {"rmse": rmse, "precision": float(np.mean(prec)), "ndcg": float(np.mean(ndcg)),
                      "coverage": len(np.unique(recs)) / n_items}
    return pd.DataFrame(rows).T[["rmse", "precision", "ndcg", "coverage"]]
