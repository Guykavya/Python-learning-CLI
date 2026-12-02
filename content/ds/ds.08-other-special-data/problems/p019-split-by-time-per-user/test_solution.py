import numpy as np
import pandas as pd

from solution import split_leave_last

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


def tiny():
    rows = [(0, 5, 4, 1), (0, 6, 3, 2), (0, 7, 5, 3), (0, 8, 2, 4),
            (1, 1, 4, 10), (1, 2, 5, 11),
            (2, 3, 3, 5), (2, 1, 4, 5), (2, 2, 2, 5)]
    return pd.DataFrame(rows, columns=["user", "item", "rating", "ts"])


def test_the_small_example():
    train, test = split_leave_last(tiny(), 2)
    assert sorted(test[test.user == 0]["item"]) == [7, 8] and sorted(train[train.user == 0]["item"]) == [5, 6], "the LAST two ratings of user 0 (by ts) are the test ratings."
    assert 1 in set(train.user) and 1 not in set(test.user), "a user with k or fewer ratings stays entirely in train."
    t1, s1 = split_leave_last(tiny(), 1)
    assert list(s1[s1.user == 2]["item"]) == [3], "three ratings with the same ts: sort by item, the last one (item 3) is held out."
    assert list(s1.user) == [0, 1, 2] and list(s1.index) == [0, 1, 2], "with k = 1 every user (all have more than one rating) holds out one rating; both frames are sorted by user and have a fresh index."


def test_properties_on_generated_ratings():
    df, _ = make_ratings(80, 40, seed=0)
    train, test = split_leave_last(df, 3)
    assert len(train) + len(test) == len(df) and set(map(tuple, train[["user", "item"]].to_numpy())).isdisjoint(set(map(tuple, test[["user", "item"]].to_numpy()))), "every rating goes to exactly one side."
    sizes = df.groupby("user").size()
    held = test.groupby("user").size()
    assert (held == 3).all() and set(held.index) == set(sizes[sizes > 3].index), "every user with more than k ratings has exactly k in test; the others none."
    last_train = train.groupby("user")["ts"].max()
    first_test = test.groupby("user")["ts"].min()
    assert (first_test.to_numpy() >= last_train.reindex(first_test.index).to_numpy()).all(), "no test rating may be earlier than that user's training ratings."
    assert list(train.columns) == list(df.columns) and train.index.equals(pd.RangeIndex(len(train))), "train must keep all the original columns and have a fresh index 0..n-1 (reset_index(drop=True))."


def test_the_input_is_not_modified_and_the_split_is_deterministic():
    df = tiny().sample(frac=1, random_state=0)
    before = df.copy()
    a = split_leave_last(df, 2)
    assert df.equals(before), "do not modify the input frame (sort a copy)."
    b = split_leave_last(tiny(), 2)
    assert a[0].equals(b[0]) and a[1].equals(b[1]), "the result must not depend on the row order of the input."
