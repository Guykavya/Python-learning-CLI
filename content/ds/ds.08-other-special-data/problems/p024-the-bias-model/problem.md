# The bias model

Chapter section 10.2. A rating is roughly `global mean + how generous the user is + how good the item is`: `r̂(u, i) = μ + b_u + b_i`. This model has **no taste**, and it is the bar for RMSE: everything personalised is judged by how much it improves on it.

Write two things.

1. `shrunk_mean(total, count, mean, C)`: the mean pulled towards `mean` when there are few data: `(total + C · mean) / (count + C)` (works on numbers and on NumPy arrays).
2. The class `BiasModel(lam_i=10.0, lam_u=15.0, iters=15)` with `fit(train, n_users, n_items)` (`train` has the columns `user, item, rating`; return `self`) and `predict_pairs(u, i)` (arrays of user and item ids, returns predictions **clipped to [1, 5]**):
   - `mu_` = the mean of the training ratings;
   - start with `bu_ = 0` for every user and `bi_ = 0` for every item; repeat `iters` times, **items first, then users**:
     `bi_[i] = (Σ over the ratings of i of (r − mu_ − bu_[u])) / (number of ratings of i + lam_i)`, then
     `bu_[u] = (Σ over the ratings of u of (r − mu_ − bi_[i])) / (number of ratings of u + lam_u)`.

The penalties `lam_i` and `lam_u` shrink the biases of items and users with few ratings towards 0. The tests compare with a slow loop version and check that the test RMSE beats the global mean on two datasets.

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
