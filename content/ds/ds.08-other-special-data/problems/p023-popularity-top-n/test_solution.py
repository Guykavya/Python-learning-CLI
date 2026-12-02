import numpy as np
import pandas as pd

from solution import Popularity

import numpy as np
import pandas as pd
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


def test_the_small_example():
    train = pd.DataFrame({"user": [0, 0, 1, 2], "item": [0, 1, 0, 2], "rating": [5, 4, 3, 5]})
    model = Popularity().fit(train, 3, 4)
    assert list(model.count_) == [2, 1, 1, 0], "count_ = number of training ratings per item."
    out = model.recommend(np.array([0, 1, 2]), 2)
    assert out.shape == (3, 2) and out.tolist() == [[2, 3], [1, 2], [0, 1]], "best-known items first, never an item the user rated, ties by the smaller item id."


def test_never_a_seen_item_and_the_right_order():
    df, _ = make_ratings(60, 200, seed=0)
    n_users, n_items = 60, 200
    model = Popularity().fit(df, n_users, n_items)
    counts = np.bincount(df["item"], minlength=n_items)
    recs = model.recommend(np.arange(n_users), 10)
    assert recs.shape == (n_users, 10) and np.issubdtype(recs.dtype, np.integer), "recommend must return an integer array with one row per user and exactly n columns."
    for u in range(n_users):
        seen = set(df.loc[df.user == u, "item"])
        assert not set(recs[u]) & seen, f"user {u} was recommended an item they already rated."
        expected = [i for i in sorted(range(n_items), key=lambda i: (-counts[i], i)) if i not in seen][:10]
        assert recs[u].tolist() == expected, f"user {u}: sort by (-count, item id) among the unseen items."


def test_a_subset_of_users_in_any_order():
    df, _ = make_ratings(30, 200, seed=1)
    model = Popularity().fit(df, 30, 200)
    all_recs = model.recommend(np.arange(30), 5)
    assert np.array_equal(model.recommend(np.array([7, 2, 19]), 5), all_recs[[7, 2, 19]]), "recommend works for any list of users, in the order given."
