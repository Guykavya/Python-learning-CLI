# The movie recommender library

Chapter section 14 (the module project, `recsys`). This problem is the module's `build` assessment. Put four recommenders behind **one interface** and an evaluator that judges them honestly. All in one `solution.py`.

**The interface** (every model, with `n_users` users and `n_items` items numbered from 0; `train` and `test` DataFrames with the columns `user, item, rating, ts`):

| method | does |
|---|---|
| `fit(train, n_users, n_items)` | learns from the training ratings only; returns `self` |
| `predict_pairs(u, i)` | arrays of user and item ids → predicted ratings in [1, 5] (`Popularity`: the global mean) |
| `score_matrix()` | an `n_users × n_items` ranking score (`Popularity`: the item counts, repeated for every user) |
| `recommend(users, k)` | integer array `(len(users), k)`: the `k` highest-scored items the user has **not** rated in `train`, best first, ties by smaller item id (assume every user has at least `k` unrated items) |

**The four models**, as in the earlier problems: `Popularity()` (p023), `BiasModel(lam_i=10, lam_u=15, iters=15)` (p024), `ItemKNN(k=30, shrinkage=10)` (p025; it builds its **own** `BiasModel` as the base, so its `fit` has the common signature) and `BiasMF(k=8, lr=0.02, reg=0.05, epochs=30, seed=0)` (p026, the SGD
factorisation under the library's name). A shared base class that implements `recommend` once is a good idea.

**The evaluator** `evaluate(models, train, test, n_users, n_items, k=10)`: `models` is a dict `{name: unfitted model}`. Fit each on `train` and return a DataFrame indexed by the names with the float columns `rmse`, `precision`, `ndcg`, `coverage`:

- `rmse`: over **all** test ratings, from `predict_pairs`;
- the other three over the users who have **at least one relevant test item** (a test rating of 4 or more): `precision` = mean precision@k, `ndcg` = mean NDCG@k (problem p020), `coverage` = the number of distinct items in all their lists divided by `n_items`.

The tests check the interface, that **no model ever recommends a rated item**, that the metrics lie in [0, 1], a slow reference computation of the metrics, and the expected ordering on two datasets: the bias model **beats popularity on RMSE** and **matrix factorisation is at least as good as the bias model on NDCG** (measured: 0.201 against 0.078 and 0.163 against 0.070 at 300 × 150).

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


## What to hand in besides the tests (chapter section 14.6)

The comparison table on two datasets, a paragraph per model (what it adds over popularity, what it costs, where it fails: cold items, popularity bias), the coverage analysis, and the offline-versus-online discussion: which model you would ship and what experiment (ds.09) you would run first.
