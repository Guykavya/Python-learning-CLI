## Approach

Fixing one side turns the non-convex factorisation into many small convex ridge regressions. Each solve minimises its part of the objective exactly, so the total can only go down. The penalty `lam · n_a` (scaled by the number of ratings) is the chapter's weighted-regularisation choice: users with five ratings are not shrunk more than users with fifty.

## Code

```python
import numpy as np


def als_fit(train, base, n_users, n_items, k=8, lam=0.05, iters=8, seed=0):
    u = train["user"].to_numpy()
    i = train["item"].to_numpy()
    y = train["rating"].to_numpy(dtype=float) - base.predict_pairs(u, i)
    r = np.random.default_rng(seed)
    P = r.normal(0, 0.1, (n_users, k))
    Q = r.normal(0, 0.1, (n_items, k))
    by_user = [np.flatnonzero(u == a) for a in range(n_users)]
    by_item = [np.flatnonzero(i == b) for b in range(n_items)]
    n_u, n_i = np.bincount(u, minlength=n_users), np.bincount(i, minlength=n_items)
    eye = np.eye(k)
    obj = []
    for _ in range(iters):
        for a in range(n_users):
            idx = by_user[a]
            if len(idx):
                A = Q[i[idx]]
                P[a] = np.linalg.solve(A.T @ A + lam * len(idx) * eye, A.T @ y[idx])
        for b in range(n_items):
            idx = by_item[b]
            if len(idx):
                A = P[u[idx]]
                Q[b] = np.linalg.solve(A.T @ A + lam * len(idx) * eye, A.T @ y[idx])
        pred = np.einsum("nk,nk->n", P[u], Q[i])
        obj.append(float(np.sum((y - pred) ** 2) + lam * (np.sum(n_u[:, None] * P ** 2) + np.sum(n_i[:, None] * Q ** 2))))
    return P, Q, obj
```

## Cost

Each half-step is `n` independent `k × k` solves: trivially parallel. The chapter's 12 iterations on 17,000 ratings took a few seconds.

## Another way

SGD (previous problem) has a learning rate to tune and wanders; ALS has none. The same identity makes **implicit-feedback** ALS cheap (chapter 13.1): `QᵀCᵤQ = QᵀQ + Qᵀ(Cᵤ − I)Q`. In the chapter's comparison ALS reached RMSE 0.703 and NDCG@10 0.076 against 0.673 and 0.087 for SGD.
