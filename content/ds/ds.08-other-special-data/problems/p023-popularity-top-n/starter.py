import numpy as np


class Popularity:
    def fit(self, train, n_users, n_items):
        self.count_ = np.bincount(train["item"], minlength=n_items)
        self.seen_ = np.zeros((n_users, n_items), dtype=bool)
        return self

    def recommend(self, users, k):
        return np.tile(np.argsort(-self.count_, kind="stable")[:k], (len(users), 1))
