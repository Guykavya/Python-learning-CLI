import numpy as np


def shrunk_mean(total, count, mean, C):
    return (total + C * mean) / (count + C)


class BiasModel:
    def __init__(self, lam_i=10.0, lam_u=15.0, iters=15):
        self.lam_i, self.lam_u, self.iters = lam_i, lam_u, iters

    def fit(self, train, n_users, n_items):
        u = train["user"].to_numpy()
        i = train["item"].to_numpy()
        r = train["rating"].to_numpy(dtype=float)
        self.mu_ = float(r.mean())
        self.bu_, self.bi_ = np.zeros(n_users), np.zeros(n_items)
        for _ in range(self.iters):
            self.bi_ = np.bincount(i, r - self.mu_ - self.bu_[u], n_items) / (np.bincount(i, minlength=n_items) + self.lam_i)
            self.bu_ = np.bincount(u, r - self.mu_ - self.bi_[i], n_users) / (np.bincount(u, minlength=n_users) + self.lam_u)
        return self

    def predict_pairs(self, u, i):
        return np.clip(self.mu_ + self.bu_[np.asarray(u)] + self.bi_[np.asarray(i)], 1, 5)
