import numpy as np
import pandas as pd
import pytest

from solution import als_fit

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


class MeanBase:
    def __init__(self, mu):
        self.mu = mu

    def predict_pairs(self, u, i):
        return np.full(len(u), self.mu)


@pytest.fixture(scope="module")
def data():
    df, _ = make_ratings(120, 60, seed=3)
    train, _ = split_leave_last(df, 3)
    return train, MeanBase(train["rating"].mean())


def test_the_objective_never_increases(data):
    train, base = data
    P, Q, obj = als_fit(train, base, 120, 60, k=6, lam=0.05, iters=8, seed=0)
    assert P.shape == (120, 6) and Q.shape == (60, 6) and len(obj) == 8, "P is users x k, Q is items x k, one objective value per iteration."
    assert np.all(np.diff(obj) <= 1e-8), f"each half-step solves its ridge problem exactly, so the objective cannot increase: {np.round(obj, 1)}"
    assert obj[-1] < 0.8 * obj[0], "and it should fall clearly."


def test_one_item_vector_is_the_exact_ridge_solution(data):
    train, base = data
    P, Q, _ = als_fit(train, base, 120, 60, k=6, lam=0.05, iters=1, seed=0)
    u, i = train["user"].to_numpy(), train["item"].to_numpy()
    y = train["rating"].to_numpy(float) - base.predict_pairs(u, i)
    b = int(np.argmax(np.bincount(i, minlength=60)))
    idx = np.flatnonzero(i == b)
    A = P[u[idx]]
    expected = np.linalg.solve(A.T @ A + 0.05 * len(idx) * np.eye(6), A.T @ y[idx])
    assert np.allclose(Q[b], expected, atol=1e-9), "with the (final) user vectors fixed, the item vector solves (A'A + lam * n_b * I) q = A'y."


def test_one_user_vector_is_the_exact_ridge_solution_for_the_initial_items(data):
    train, base = data
    P, _, _ = als_fit(train, base, 120, 60, k=6, lam=0.05, iters=1, seed=0)
    r = np.random.default_rng(0)
    r.normal(0, 0.1, (120, 6))
    Q0 = r.normal(0, 0.1, (60, 6))
    u, i = train["user"].to_numpy(), train["item"].to_numpy()
    y = train["rating"].to_numpy(float) - base.predict_pairs(u, i)
    a = 7
    idx = np.flatnonzero(u == a)
    A = Q0[i[idx]]
    expected = np.linalg.solve(A.T @ A + 0.05 * len(idx) * np.eye(6), A.T @ y[idx])
    assert np.allclose(P[a], expected, atol=1e-9), "the first half-step uses the INITIAL item vectors (second draw of the generator); the penalty is lam * n_a."
    lstsq = np.linalg.lstsq(np.vstack([A, np.sqrt(0.05 * len(idx)) * np.eye(6)]), np.r_[y[idx], np.zeros(6)], rcond=None)[0]
    assert np.allclose(expected, lstsq, atol=1e-9), "(sanity) the same as least squares on the augmented system."


def test_users_without_ratings_keep_their_initial_vectors(data):
    train, base = data
    only = train[train["user"] != 5]
    P, _, _ = als_fit(only, base, 120, 60, k=6, iters=2, seed=0)
    P0 = np.random.default_rng(0).normal(0, 0.1, (120, 6))
    assert np.allclose(P[5], P0[5]), "a user with no ratings is skipped (no solve of an empty system)."
