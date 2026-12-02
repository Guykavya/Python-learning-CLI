import numpy as np


def shrunk_mean(total, count, mean, C):
    return total / np.maximum(count, 1)


class BiasModel:
    def __init__(self, lam_i=10.0, lam_u=15.0, iters=15):
        self.lam_i, self.lam_u, self.iters = lam_i, lam_u, iters

    def fit(self, train, n_users, n_items):
        self.mu_ = train["rating"].mean()
        self.bu_, self.bi_ = np.zeros(n_users), np.zeros(n_items)
        return self

    def predict_pairs(self, u, i):
        return np.full(len(u), self.mu_)
