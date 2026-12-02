import numpy as np
import pandas as pd
import pytest

from solution import MF_SGD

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


def bias_rmse(train, test, n_users, n_items):
    u, i, r = train["user"].to_numpy(), train["item"].to_numpy(), train["rating"].to_numpy(float)
    mu, bu, bi = r.mean(), np.zeros(n_users), np.zeros(n_items)
    for _ in range(15):
        bi = np.bincount(i, r - mu - bu[u], n_items) / (np.bincount(i, minlength=n_items) + 10.0)
        bu = np.bincount(u, r - mu - bi[i], n_users) / (np.bincount(u, minlength=n_users) + 15.0)
    p = np.clip(mu + bu[test["user"]] + bi[test["item"]], 1, 5)
    return float(np.sqrt(np.mean((p - test["rating"].to_numpy()) ** 2)))


@pytest.fixture(scope="module", params=[0, 1])
def split(request):
    df, _ = make_ratings(300, 150, seed=request.param)
    return split_leave_last(df, 3)


def test_training_error_falls_at_every_epoch(split):
    train, _ = split
    m = MF_SGD(epochs=12).fit(train, 300, 150)
    h = np.array(m.history_)
    assert len(h) == 12 and np.all(np.diff(h) < 0), f"the training RMSE must fall at EVERY epoch; got {np.round(h, 4)}. Check the update signs and the use of the old P[a]."
    assert h[-1] < 0.85 * h[0] or h[-1] < 0.75, "and it should fall noticeably."


def test_beats_the_bias_model_on_held_out_ratings(split):
    train, test = split
    m = MF_SGD(k=8, lr=0.02, reg=0.05, epochs=30).fit(train, 300, 150)
    rmse = float(np.sqrt(np.mean((m.predict_pairs(test["user"].to_numpy(), test["item"].to_numpy()) - test["rating"].to_numpy()) ** 2)))
    base = bias_rmse(train, test, 300, 150)
    assert rmse < 0.92 * base, f"test RMSE {rmse:.3f} against {base:.3f} for the bias model: the latent factors should find taste (measured ratios 0.82 and 0.85)."


def test_seed_reproduces_and_scores_are_consistent(split):
    train, test = split
    a = MF_SGD(epochs=3, seed=5).fit(train, 300, 150)
    b = MF_SGD(epochs=3, seed=5).fit(train, 300, 150)
    c = MF_SGD(epochs=3, seed=6).fit(train, 300, 150)
    assert np.array_equal(a.P, b.P) and not np.array_equal(a.P, c.P), "all randomness comes from default_rng(seed)."
    S = a.score_matrix()
    assert S.shape == (300, 150), "score_matrix must have one row per user and one column per item."
    u, i = test["user"].to_numpy()[:50], test["item"].to_numpy()[:50]
    assert np.allclose(np.clip(S[u, i], 1, 5), a.predict_pairs(u, i)), "predict_pairs = clip(score_matrix entry, 1, 5)."
