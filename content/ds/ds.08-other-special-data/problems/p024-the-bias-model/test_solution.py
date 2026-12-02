import numpy as np
import pandas as pd
import pytest

from solution import BiasModel, shrunk_mean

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

def split_leave_last(df, k=3):
    d = df.sort_values(["user", "ts", "item"]).reset_index(drop=True)
    from_end = d.groupby("user").cumcount(ascending=False)
    n = d.groupby("user")["item"].transform("size")
    held_out = (from_end < k) & (n > k)
    return d[~held_out].reset_index(drop=True), d[held_out].reset_index(drop=True)


def test_shrunk_mean():
    assert shrunk_mean(5.0, 1, 3.0, 10) == (5.0 + 30.0) / 11, "(total + C * mean) / (count + C): one 5-star rating is pulled almost all the way to the mean."
    out = shrunk_mean(np.array([10.0, 0.0]), np.array([2, 0]), 3.5, 4)
    assert np.allclose(out, [(10 + 14) / 6, 3.5]), "with no data at all the shrunk mean IS the global mean; and it works on arrays."
    assert abs(shrunk_mean(100.0, 10 ** 6, 3.0, 10) - 100.0 / 10 ** 6) < 1e-3, "with lots of data the prior hardly matters."


def slow_bias(train, n_users, n_items, lam_i, lam_u, iters):
    rows = list(zip(train["user"], train["item"], train["rating"].astype(float)))
    mu = sum(r for _, _, r in rows) / len(rows)
    bu, bi = [0.0] * n_users, [0.0] * n_items
    for _ in range(iters):
        for i in range(n_items):
            res = [r - mu - bu[u] for u, ii, r in rows if ii == i]
            bi[i] = sum(res) / (len(res) + lam_i)
        for u in range(n_users):
            res = [r - mu - bi[i] for uu, i, r in rows if uu == u]
            bu[u] = sum(res) / (len(res) + lam_u)
    return mu, np.array(bu), np.array(bi)


def test_equals_a_slow_loop_version():
    df, _ = make_ratings(30, 25, seed=2)
    mu, bu, bi = slow_bias(df, 30, 25, 10.0, 15.0, 6)
    m = BiasModel(lam_i=10.0, lam_u=15.0, iters=6).fit(df, 30, 25)
    assert abs(m.mu_ - mu) < 1e-12, "mu_ = the mean of the training ratings."
    assert np.allclose(m.bi_, bi, atol=1e-10), "bi_: sum of (r - mu - bu[u]) over the ratings of the item, divided by (count + lam_i). Items are updated first."
    assert np.allclose(m.bu_, bu, atol=1e-10), "bu_: the same for users, using the NEW item biases."


def test_predictions_are_clipped_and_users_without_data_get_the_item_effect():
    df, _ = make_ratings(30, 25, seed=2)
    m = BiasModel().fit(df, 50, 25)                      # users 30..49 never appear in the training data
    p = m.predict_pairs(np.arange(50), np.zeros(50, dtype=int))
    assert p.min() >= 1 and p.max() <= 5, "clip the predictions to the rating scale."
    assert np.allclose(m.bu_[30:], 0), "a user without ratings keeps a bias of 0 (the shrinkage pulls it to 0)."


@pytest.mark.parametrize("seed", [0, 1])
def test_beats_the_global_mean_on_held_out_ratings(seed):
    df, _ = make_ratings(300, 150, seed=seed)
    train, test = split_leave_last(df, 3)
    m = BiasModel().fit(train, 300, 150)
    rmse = lambda p: float(np.sqrt(np.mean((p - test["rating"].to_numpy()) ** 2)))
    baseline = rmse(np.full(len(test), train["rating"].mean()))
    ours = rmse(m.predict_pairs(test["user"].to_numpy(), test["item"].to_numpy()))
    assert ours < 0.9 * baseline, f"test RMSE {ours:.3f} against {baseline:.3f} for the global mean: the user and item biases must explain a good part of the ratings (measured ratio about 0.85)."
