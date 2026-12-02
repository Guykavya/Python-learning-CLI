import math

import numpy as np
import pandas as pd
import pytest

import solution as rs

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

N_USERS, N_ITEMS = 300, 200


def models():
    return {"popularity": rs.Popularity(), "bias": rs.BiasModel(), "item-kNN": rs.ItemKNN(k=30), "mf": rs.BiasMF(k=8, epochs=20)}


@pytest.fixture(scope="module", params=[0, 1])
def run(request):
    df, _ = make_ratings(N_USERS, N_ITEMS, seed=request.param)
    train, test = split_leave_last(df, 3)
    ms = models()
    table = rs.evaluate(ms, train, test, N_USERS, N_ITEMS, k=10)
    return train, test, ms, table


def test_the_interface_of_every_model(run):
    train, test, ms, _ = run
    for name, m in ms.items():                                   # fitted by evaluate()
        pred = m.predict_pairs(test["user"].to_numpy()[:50], test["item"].to_numpy()[:50])
        assert pred.shape == (50,) and pred.min() >= 1 and pred.max() <= 5, f"{name}: predict_pairs returns ratings in [1, 5]."
        assert m.score_matrix().shape == (N_USERS, N_ITEMS), f"{name}: score_matrix is users x items."
        assert m.recommend(np.array([3, 1]), 7).shape == (2, 7), f"{name}: recommend returns (len(users), k)."
    small, _ = make_ratings(40, 30, seed=5)
    fresh = [rs.Popularity(), rs.BiasModel(), rs.ItemKNN(k=5), rs.BiasMF(epochs=1)]
    for m in fresh:
        assert m.fit(small, 40, 30) is m, f"{type(m).__name__}: fit returns self."


def test_no_model_recommends_a_rated_item(run):
    train, _, ms, _ = run
    users = np.arange(N_USERS)
    rated = {(u, i) for u, i in zip(train["user"], train["item"])}
    for name, m in ms.items():
        recs = m.recommend(users, 10)
        bad = [(u, int(i)) for u in users for i in recs[u] if (u, int(i)) in rated]
        assert not bad, f"{name} recommended items the user had already rated, e.g. {bad[:3]}"
        assert all(len(set(r)) == 10 for r in recs), f"{name}: a list must not repeat an item."


def test_the_table_has_the_right_shape_and_ranges(run):
    _, _, _, table = run
    assert list(table.index) == ["popularity", "bias", "item-kNN", "mf"] and list(table.columns) == ["rmse", "precision", "ndcg", "coverage"], "the table needs these rows in order (popularity, bias, item-kNN, mf) and these columns in order (rmse, precision, ndcg, coverage)."
    assert table.dtypes.map(lambda d: d.kind).eq("f").all(), "all four columns are floats."
    assert ((table[["precision", "ndcg", "coverage"]] >= 0) & (table[["precision", "ndcg", "coverage"]] <= 1)).all().all(), "precision, ndcg and coverage are fractions: they must lie between 0 and 1."
    assert (table["rmse"] > 0).all(), "rmse must be positive for every model."


def test_metrics_equal_a_slow_reference_computation(run):
    train, test, ms, table = run
    relevant = test[test["rating"] >= 4].groupby("user")["item"].apply(set).to_dict()
    users = sorted(relevant)
    pop = ms["popularity"].fit(train, N_USERS, N_ITEMS)
    recs = pop.recommend(np.array(users), 10)
    prec, ndcg = [], []
    for n, u in enumerate(users):
        hits = [1 if int(i) in relevant[u] else 0 for i in recs[n]]
        prec.append(sum(hits) / 10)
        ideal = sum(1 / math.log2(p + 2) for p in range(min(len(relevant[u]), 10)))
        ndcg.append(sum(h / math.log2(p + 2) for p, h in enumerate(hits)) / ideal)
    assert abs(table.loc["popularity", "precision"] - np.mean(prec)) < 1e-9, "precision@k over the users with a relevant test item."
    assert abs(table.loc["popularity", "ndcg"] - np.mean(ndcg)) < 1e-9, "NDCG@k with the ideal list of min(n_relevant, k) hits."
    assert abs(table.loc["popularity", "coverage"] - len(np.unique(recs)) / N_ITEMS) < 1e-9, "coverage = distinct recommended items / n_items."
    mu = train["rating"].mean()
    assert abs(table.loc["popularity", "rmse"] - np.sqrt(np.mean((mu - test["rating"].to_numpy()) ** 2))) < 1e-9, "popularity predicts the global mean of the training ratings."


def test_the_expected_ordering(run):
    _, _, _, t = run
    assert t.loc["bias", "rmse"] < t.loc["popularity", "rmse"], "the bias model must beat the global mean on RMSE."
    assert t.loc["mf", "rmse"] < t.loc["bias", "rmse"], "so must the factorisation (it finds taste)."
    assert t.loc["mf", "ndcg"] >= t.loc["bias", "ndcg"], f"the factorisation must rank at least as well as the bias model: {t['ndcg'].round(3).to_dict()}"
    assert t.loc["item-kNN", "ndcg"] > t.loc["popularity", "ndcg"], "item-based collaborative filtering beats popularity on NDCG in this data."


def test_fitting_twice_gives_the_same_model():
    small, _ = make_ratings(40, 30, seed=5)
    for make in (lambda: rs.BiasModel(), lambda: rs.ItemKNN(k=5), lambda: rs.BiasMF(epochs=2, seed=3)):
        a, b = make().fit(small, 40, 30).score_matrix(), make().fit(small, 40, 30).score_matrix()
        assert np.array_equal(a, b), "no hidden randomness: the same data (and seed) give the same scores."
