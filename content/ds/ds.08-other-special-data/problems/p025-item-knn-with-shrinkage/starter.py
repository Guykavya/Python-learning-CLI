import numpy as np


class ItemKNN:
    def __init__(self, k=30, shrinkage=10):
        self.k, self.shrinkage = k, shrinkage

    def fit(self, train, n_users, n_items, base):
        self.base_ = base
        self.S_ = np.zeros((n_items, n_items))
        self.Rc_ = np.zeros((n_users, n_items))
        return self

    def predict_pairs(self, u, i):
        return self.base_.predict_pairs(u, i)

    def score_matrix(self):
        return self.Rc_ @ self.S_

    def recommend(self, users, k):
        return np.zeros((len(users), k), dtype=int)
