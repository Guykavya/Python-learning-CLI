import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

from solution import best_ccp_alpha


@pytest.fixture(scope="module")
def data():
    d = load_breast_cancer()
    X_tr, _, y_tr, _ = train_test_split(d.data, d.target, test_size=0.3, random_state=0, stratify=d.target)
    return X_tr, y_tr


def test_best_alpha(data):
    X, y = data
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    a = best_ccp_alpha(X, y, cv)
    path = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(X, y)
    assert any(np.isclose(a, p) for p in path.ccp_alphas[:-1]), "return one of the path's alphas (without the last one, which leaves only the root)."
    full = DecisionTreeClassifier(random_state=0).fit(X, y)
    pruned = DecisionTreeClassifier(ccp_alpha=a, random_state=0).fit(X, y)
    assert pruned.get_n_leaves() < full.get_n_leaves(), "the chosen tree should be smaller than the fully grown one."
    s_full = cross_val_score(DecisionTreeClassifier(random_state=0), X, y, cv=cv).mean()
    s_pruned = cross_val_score(DecisionTreeClassifier(ccp_alpha=a, random_state=0), X, y, cv=cv).mean()
    assert s_pruned >= s_full - 0.01, "the pruned tree must validate no worse than the full tree (it is chosen by the same CV)."
    scores = {p: cross_val_score(DecisionTreeClassifier(ccp_alpha=p, random_state=0), X, y, cv=cv).mean() for p in path.ccp_alphas[:-1]}
    top = max(scores.values())
    assert np.isclose(a, max(p for p, s in scores.items() if s == top)), "on a tie of CV scores return the LARGEST alpha (smallest tree)."


def test_never_the_root_only():
    r = np.random.default_rng(0)
    X = r.normal(size=(120, 3))
    y = (X[:, 0] > 0).astype(int)
    a = best_ccp_alpha(X, y, 3)
    assert DecisionTreeClassifier(ccp_alpha=a, random_state=0).fit(X, y).get_n_leaves() >= 2, "the last alpha prunes to the root: leave it out."
