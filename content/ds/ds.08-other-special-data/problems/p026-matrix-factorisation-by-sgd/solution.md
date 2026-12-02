## Approach

SGD takes a small step for each rating instead of one big step for all of them. With a small learning rate it needs many passes before it finds the taste signal: the chapter's validation RMSE fell from 0.838 after one epoch to 0.664 after thirty, and a run of 5 or 10 epochs would have wrongly concluded that factorisation does not help.

## Code

```python
import numpy as np


class MF_SGD:
    def __init__(self, k=8, lr=0.02, reg=0.05, epochs=30, seed=0):
        self.k, self.lr, self.reg, self.epochs, self.seed = k, lr, reg, epochs, seed

    def fit(self, train, n_users, n_items):
        rng = np.random.default_rng(self.seed)
        u = train["user"].to_numpy()
        i = train["item"].to_numpy()
        y = train["rating"].to_numpy(dtype=float)
        self.mu_ = float(y.mean())
        self.bu_, self.bi_ = np.zeros(n_users), np.zeros(n_items)
        self.P = rng.normal(0, 0.1, (n_users, self.k))
        self.Q = rng.normal(0, 0.1, (n_items, self.k))
        self.history_ = []
        for _ in range(self.epochs):
            for n in rng.permutation(len(y)):
                a, b = u[n], i[n]
                e = y[n] - (self.mu_ + self.bu_[a] + self.bi_[b] + self.P[a] @ self.Q[b])
                self.bu_[a] += self.lr * (e - self.reg * self.bu_[a])
                self.bi_[b] += self.lr * (e - self.reg * self.bi_[b])
                p_old = self.P[a].copy()
                self.P[a] += self.lr * (e * self.Q[b] - self.reg * self.P[a])
                self.Q[b] += self.lr * (e * p_old - self.reg * self.Q[b])
            self.history_.append(float(np.sqrt(np.mean((self.predict_pairs(u, i) - y) ** 2))))
        return self

    def predict_pairs(self, u, i):
        u, i = np.asarray(u), np.asarray(i)
        return np.clip(self.mu_ + self.bu_[u] + self.bi_[i] + np.einsum("nk,nk->n", self.P[u], self.Q[i]), 1, 5)

    def score_matrix(self):
        return self.mu_ + self.bu_[:, None] + self.bi_[None, :] + self.P @ self.Q.T
```

## Cost

`O(epochs × ratings × k)`; 30 epochs on 8,000 ratings take about 2 seconds in plain Python.

## Another way

The number of factors and the penalty are tuned on a validation slice, never on the test set (chapter 12.3: `k = 1` too little, `k = 4` best, `k = 16` overfits, `reg = 0.2` underfits). ALS (next problem) solves each half-step in closed form and needs no learning rate. In the chapter MF had the lowest RMSE of all (0.673) but **not** the best ranking (item-kNN did).
