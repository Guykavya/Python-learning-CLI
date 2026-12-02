import numpy as np
import pandas as pd

from solution import ItemKNN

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


class Base:
    """A fixed base model: item i is expected at 3.3 + 0.05 i (never an integer, so no residual is exactly 0)."""
    def predict_pairs(self, u, i):
        return 3.3 + 0.05 * np.asarray(i, dtype=float)


def tiny():
    rng = np.random.default_rng(3)
    cells = [(u, i) for u in range(6) for i in range(5) if rng.random() < 0.7]
    return pd.DataFrame([(u, i, int(rng.integers(1, 6)), 0) for u, i in cells], columns=["user", "item", "rating", "ts"])


def slow_similarity(df, n_users, n_items, shrinkage, k):
    res = np.zeros((n_users, n_items))
    rated = np.zeros((n_users, n_items), dtype=bool)
    for u, i, r in zip(df["user"], df["item"], df["rating"]):
        res[u, i] = r - (3.3 + 0.05 * i)
        rated[u, i] = True
    S = np.zeros((n_items, n_items))
    for a in range(n_items):
        for b in range(n_items):
            if a == b:
                continue
            x, y = res[:, a], res[:, b]
            cos = sum(x[u] * y[u] for u in range(n_users)) / (max(np.sqrt(sum(v * v for v in x)), 1e-12) * max(np.sqrt(sum(v * v for v in y)), 1e-12))
            co = sum(1 for u in range(n_users) if rated[u, a] and rated[u, b])
            S[a, b] = cos * co / (co + shrinkage)
    for a in range(n_items):
        keep = set(np.argsort(-np.abs(S[a]), kind="stable")[:k])
        for b in range(n_items):
            if b not in keep:
                S[a, b] = 0.0
    return S, res


def test_similarity_matches_a_slow_loop_version():
    df = tiny()
    for k, sh in [(5, 0), (2, 3), (3, 10)]:
        S, _ = slow_similarity(df, 6, 5, sh, k)
        model = ItemKNN(k=k, shrinkage=sh).fit(df, 6, 5, Base())
        assert np.allclose(model.S_, S, atol=1e-12), f"k={k}, shrinkage={sh}: cosine of the residual columns, times co/(co+shrinkage), diagonal 0, then only the k largest |S| per row."


def test_predictions_match_a_slow_loop_version():
    df = tiny()
    S, res = slow_similarity(df, 6, 5, 3, 2)
    model = ItemKNN(k=2, shrinkage=3).fit(df, 6, 5, Base())
    for u in range(6):
        for i in range(5):
            num = sum(S[i, j] * res[u, j] for j in range(5))
            den = sum(abs(S[i, j]) for j in range(5) if res[u, j] != 0)
            expected = float(np.clip(3.3 + 0.05 * i + num / max(den, 1e-9), 1, 5))
            got = float(model.predict_pairs(np.array([u]), np.array([i]))[0])
            assert abs(got - expected) < 1e-9, f"user {u}, item {i}: base + sum S[i,j] res[u,j] / sum |S[i,j]| over the items the user rated."


def test_shrinkage_shrinks():
    df, _ = make_ratings(40, 25, seed=0)
    a = ItemKNN(k=25, shrinkage=0).fit(df, 40, 25, Base()).S_
    b = ItemKNN(k=25, shrinkage=20).fit(df, 40, 25, Base()).S_
    assert np.abs(b).sum() < np.abs(a).sum() and np.all(np.abs(b) <= np.abs(a) + 1e-12), "shrinkage can only reduce a similarity."


def test_recommendations_never_contain_seen_items():
    df, _ = make_ratings(60, 200, seed=1)
    model = ItemKNN(k=10).fit(df, 60, 200, Base())
    recs = model.recommend(np.arange(60), 5)
    assert recs.shape == (60, 5), "recommend must return one row of 5 items for each of the 60 users, and none of them an already seen item."
    for u in range(60):
        assert not set(recs[u]) & set(df.loc[df.user == u, "item"]), f"user {u} was recommended an item already rated."
    scores = model.score_matrix()
    assert np.allclose(scores, np.maximum(model.Rc_, 0) @ np.maximum(model.S_, 0)), "score_matrix = max(Rc, 0) @ max(S, 0)."
