# Matrix factorisation by SGD

Chapter section 12.2. Give every user `u` a vector `p_u` and every item `i` a vector `q_i` of `k` numbers (the **latent factors**) and predict `r̂(u, i) = μ + b_u + b_i + p_u · q_i`. Fit them to the observed ratings by stochastic gradient descent.

Write `MF_SGD(k=8, lr=0.02, reg=0.05, epochs=30, seed=0)` with `fit(train, n_users, n_items)` (return `self`) and `predict_pairs(u, i)` (clipped to [1, 5]):

- `rng = np.random.default_rng(seed)`; `mu_` = mean of the ratings; `bu_`, `bi_` start at 0; `P = rng.normal(0, 0.1, (n_users, k))` then `Q = rng.normal(0, 0.1, (n_items, k))` (in this order);
- every **epoch**: visit all training ratings in the order `rng.permutation(n_ratings)`; for each rating (user `a`, item `b`, value `y`) with error `e = y − (mu_ + bu_[a] + bi_[b] + P[a]·Q[b])`:
  `bu_[a] += lr·(e − reg·bu_[a])`, `bi_[b] += lr·(e − reg·bi_[b])`, and, using the **old** `P[a]` in the second line,
  `P[a] += lr·(e·Q[b] − reg·P[a])`, `Q[b] += lr·(e·P_old[a] − reg·Q[b])`;
- after each epoch append the **training RMSE** (on the unclipped-then-clipped predictions of `predict_pairs`) to `history_`;
- `score_matrix()` returns the `n_users × n_items` matrix of `μ + b_u + b_i + P Qᵀ`.

The tests check that the training RMSE **falls at every epoch**, that the same seed reproduces the model, and that on two datasets (300 users × 150 items, last 3 ratings of each user held out) the test RMSE beats the bias model's by a clear margin (measured ratios 0.82 and 0.85).

<details><summary>The ratings generator the tests use (chapter section 8.3)</summary>

```python
GENRES = ["Action", "Comedy", "Drama", "Sci-Fi"]

def make_ratings(n_users=600, n_items=300, seed=0):
    r = np.random.default_rng(seed)
    k = len(GENRES)
    P, Q = r.normal(0, 1, (n_users, k)), r.normal(0, 1, (n_items, k))               # hidden tastes and hidden genre loadings
    bu, bi = r.normal(0, 0.35, n_users), r.normal(0, 0.5, n_items)
    pop = np.exp(r.normal(0, 1.0, n_items))                                          # some movies are far more visible
    release = r.integers(0, 330, n_items); release[:90] = 0                          # 90 old movies, the rest released during the year
    release[-24:] = r.integers(345, 362, 24)                                          # 24 movies arrive in the last three weeks: they will be cold
    activity = np.clip(r.lognormal(np.log(25), 0.7, n_users).astype(int), 5, 150)
    rows = []
    for u in range(n_users):
        aff = Q @ P[u]
        w = pop * np.exp(0.5 * aff)                                                   # people watch popular movies and movies they expect to like
        chosen = r.choice(n_items, size=min(activity[u], n_items), replace=False, p=w / w.sum())
        for i in chosen:
            t = int(r.integers(release[i], 365))
            rating = np.clip(np.round(3.4 + bu[u] + bi[i] + aff[i] / np.sqrt(k) + r.normal(0, 0.45)), 1, 5)
            rows.append((u, int(i), int(rating), t))
    df = pd.DataFrame(rows, columns=["user", "item", "rating", "ts"])
    items = pd.DataFrame({"item": np.arange(n_items), "genre": [GENRES[g] for g in Q.argmax(1)], "release": release})
    return df, items
```

</details>
