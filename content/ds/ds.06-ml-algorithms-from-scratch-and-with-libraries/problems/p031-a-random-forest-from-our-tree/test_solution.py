import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from solution import ForestScratch


def sk_tree(max_features, seed):
    return DecisionTreeClassifier(max_features=max_features, random_state=seed)


@pytest.fixture(scope="module")
def cancer():
    d = load_breast_cancer()
    return train_test_split(d.data, d.target, test_size=0.3, random_state=0, stratify=d.target)


def test_statistical_match(cancer):
    X_tr, X_te, y_tr, y_te = cancer
    ours = [np.mean(ForestScratch(25, seed=s, make_tree=sk_tree).fit(X_tr, y_tr).predict(X_te) == y_te) for s in range(3)]
    sk = [RandomForestClassifier(n_estimators=25, random_state=s).fit(X_tr, y_tr).score(X_te, y_te) for s in range(3)]
    assert abs(np.mean(ours) - np.mean(sk)) <= 0.03, f"mean accuracy over 3 seeds: ours {np.mean(ours):.3f}, sklearn {np.mean(sk):.3f}: bootstrap + sqrt(d) features + averaged probabilities."


def test_uses_bootstrap_and_sqrt_features(cancer):
    X_tr, _, y_tr, _ = cancer
    calls = []

    class Spy(DecisionTreeClassifier):
        def fit(self, X, y, **kw):
            calls.append((self.max_features, len(np.unique(X, axis=0)), len(X)))
            return super().fit(X, y, **kw)

    ForestScratch(10, seed=1, make_tree=lambda mf, s: Spy(max_features=mf, random_state=s)).fit(X_tr, y_tr)
    assert len(calls) == 10, "one tree per n_trees."
    assert all(mf == 5 for mf, _, _ in calls), "30 features: max_features='sqrt' means int(sqrt(30)) = 5 per split."
    assert all(n == len(X_tr) for _, _, n in calls), "a bootstrap sample has n rows..."
    assert all(u < len(X_tr) for _, u, _ in calls), "...drawn WITH replacement, so some rows repeat and fewer than n are distinct."
    assert len({u for _, u, _ in calls}) > 1, "each tree gets its own bootstrap sample."


def test_reproducible(cancer):
    X_tr, X_te, y_tr, _ = cancer
    a = ForestScratch(15, seed=4, make_tree=sk_tree).fit(X_tr, y_tr).predict_proba(X_te)
    b = ForestScratch(15, seed=4, make_tree=sk_tree).fit(X_tr, y_tr).predict_proba(X_te)
    assert np.array_equal(a, b), "the same seed must give the same forest: draw everything from default_rng(seed)."
    assert np.allclose(a.sum(1), 1.0), "averaged probabilities still sum to 1 per row."


def test_missing_class_in_a_bootstrap():
    r = np.random.default_rng(0)
    X = r.normal(size=(40, 4))
    y = np.array(["a"] * 20 + ["b"] * 19 + ["rare"])
    X[-1] += 6
    f = ForestScratch(30, seed=0, make_tree=sk_tree).fit(X, y)
    P = f.predict_proba(X)
    assert P.shape == (40, 3) and list(f.classes_) == ["a", "b", "rare"], "the forest has all 3 classes even if a bootstrap sample misses 'rare'."
    assert np.allclose(P.sum(1), 1.0), "put each tree's columns under the right class (use the tree's classes_)."


def test_oob_score(cancer):
    X_tr, X_te, y_tr, y_te = cancer
    f = ForestScratch(25, seed=0, make_tree=sk_tree).fit(X_tr, y_tr)
    oob = f.oob_score(X_tr, y_tr)
    test_acc = np.mean(f.predict(X_te) == y_te)
    assert 0.85 < oob < 1.0, "the OOB score is an accuracy measured on rows each tree did not see: around 0.95 here, never 1.0."
    assert abs(oob - test_acc) < 0.06, "the OOB score should be close to the test accuracy: it is a free validation estimate."
