import numpy as np
import pytest
from sklearn.base import clone
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

from solution import LinearRegressionGD

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_matches_linear_regression(seed):
    X, y = regression_data(seed)
    ours = LinearRegressionGD().fit(X, y)
    sk = LinearRegression().fit(X, y)
    assert np.shape(ours.coef_) == (X.shape[1],), "coef_ has one weight per column (shape (d,))."
    assert np.allclose(ours.coef_, sk.coef_, rtol=0, atol=1e-6), "coef_ differs: are the weights converted back to original units (divide by the std)?"
    assert abs(ours.intercept_ - sk.intercept_) < 1e-6, "intercept_ differs: subtract sum(w_z * mean / std)."
    assert np.allclose(ours.predict(X[:10]), sk.predict(X[:10]), atol=1e-6), "predictions on the first rows must match scikit-learn: check the intercept and the coefficients together."
    assert ours.n_iter_ < 5000, "n_iter_ should be a few hundred: is the stopping rule on max|grad| < tol?"


def test_fit_returns_self_and_score():
    X, y = regression_data(1)
    m = LinearRegressionGD()
    assert m.fit(X, y) is m, "fit must return self."
    assert abs(m.score(X, y) - LinearRegression().fit(X, y).score(X, y)) < 1e-9, "score comes from RegressorMixin (R²)."


def test_contract_and_clone():
    m = LinearRegressionGD(learning_rate=0.05, max_iter=500, tol=1e-8)
    assert m.get_params() == {"learning_rate": 0.05, "max_iter": 500, "tol": 1e-8}, "__init__ must store exactly its arguments, under the same names."
    c = clone(m)
    assert c is not m and c.get_params() == m.get_params(), "clone must give a new object with the same parameters: get_params of the clone must equal the original."
    assert not hasattr(c, "coef_"), "a clone is unfitted: do not compute anything in __init__."


def test_cross_val_score():
    X, y = regression_data(2)
    cv = KFold(5, shuffle=True, random_state=0)
    ours = cross_val_score(LinearRegressionGD(), X, y, cv=cv)
    sk = cross_val_score(LinearRegression(), X, y, cv=cv)
    assert np.allclose(ours, sk, atol=1e-8), "inside cross_val_score every fold must give the same R² as LinearRegression."
