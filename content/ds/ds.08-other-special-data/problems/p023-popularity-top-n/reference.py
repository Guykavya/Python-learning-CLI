import numpy as np


class Popularity:
    def fit(self, train, n_users, n_items):
        self.count_ = np.bincount(train["item"].to_numpy(), minlength=n_items)
        self.seen_ = np.zeros((n_users, n_items), dtype=bool)
        self.seen_[train["user"].to_numpy(), train["item"].to_numpy()] = True
        return self

    def recommend(self, users, k):
        out = []
        order = np.argsort(-self.count_, kind="stable")                 # most rated first, ties: smaller item id first
        for u in np.asarray(users):
            candidates = order[~self.seen_[u][order]]
            out.append(candidates[:k])
        return np.array(out, dtype=int)
