import numpy as np
import pytest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from solution import train_knn


def people(n, seed):
    r = np.random.default_rng(seed)
    age = r.uniform(20, 70, n)
    income = r.normal(60000, 20000, n)
    y = ((age - 45) / 8 + r.normal(0, 0.7, n) > 0).astype(int)
    return np.column_stack([income, age]), y


class SpyScaler(StandardScaler):
    seen = []                                   # class-level: survives sklearn's clone()

    def fit(self, X, y=None, sample_weight=None):
        SpyScaler.seen.append(np.array(X, copy=True))
        return super().fit(X, y, sample_weight)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_accuracy_after_the_fix(seed):
    X_tr, y_tr = people(400, seed)
    X_te, y_te = people(200, seed + 100)
    model, acc = train_knn(X_tr, y_tr, X_te, y_te)
    assert isinstance(model, Pipeline), "return a fitted Pipeline (scaler + KNeighborsClassifier), not a bare model."
    assert abs(acc - model.score(X_te, y_te)) < 1e-12, "test_accuracy must be the returned model's accuracy on the test rows."
    assert acc >= 0.82, f"test accuracy {acc:.3f}: without scaling, income (thousands) drowns age (tens) in the distances."


def test_scaler_never_sees_test_rows():
    SpyScaler.seen.clear()
    X_tr, y_tr = people(400, 3)
    X_te, y_te = people(200, 103)
    model, _ = train_knn(X_tr, y_tr, X_te, y_te, scaler_cls=SpyScaler)
    assert SpyScaler.seen, "use scaler_cls() as the first step of the pipeline."
    test_rows = {tuple(r) for r in X_te}
    for arr in SpyScaler.seen:
        assert len(arr) <= len(X_tr), "the scaler was fitted on more rows than the training set."
        assert not any(tuple(r) in test_rows for r in arr), "the scaler was fitted on test rows: fit only on training data."
    assert any(len(a) < len(X_tr) for a in SpyScaler.seen), "the scaler should be refitted inside each CV fold (it belongs in the pipeline)."


def test_k_does_not_depend_on_the_test_labels():
    X_tr, y_tr = people(400, 4)
    X_te, y_te = people(200, 104)
    m1, _ = train_knn(X_tr, y_tr, X_te, y_te)
    m2, _ = train_knn(X_tr, y_tr, X_te, np.random.default_rng(0).permutation(y_te))
    k1, k2 = m1[-1].n_neighbors, m2[-1].n_neighbors
    assert k1 == k2, "the chosen k changed when the test labels were shuffled: k must be chosen by CV on the training rows only."
