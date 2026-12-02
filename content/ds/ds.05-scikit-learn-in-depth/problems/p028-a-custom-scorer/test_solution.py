import numpy as np
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score

from solution import within_10pct, within_10pct_scorer


def test_metric_example_and_edges():
    assert within_10pct([100, 200, 50], [105, 230, 51]) == pytest.approx(2 / 3), "100 vs 105 is 5% (yes), 200 vs 230 is 15% (no), 50 vs 51 is 2% (yes)."
    assert within_10pct([100], [110]) == 1.0, "exactly 10% off counts (<=)."
    assert within_10pct([10, 20], [0, 0]) == 0.0, "if the predictions are 0 and the truth is not, those rows are not within 10%: give 0.0 and do not divide by zero."
    assert isinstance(within_10pct([1.0], [1.0]), float), "return a plain float."


def test_scorer_matches_the_metric(cars):
    X = cars[["year", "owners"]].to_numpy(dtype=float)
    y = cars["price_lakh"].to_numpy()
    m = Ridge().fit(X[:900], y[:900])
    s = within_10pct_scorer()(m, X[900:], y[900:])
    assert s == pytest.approx(within_10pct(y[900:], m.predict(X[900:]))), "scorer(model, X, y) must equal the metric of model.predict(X) against y."
    assert 0 <= s <= 1, "a fraction of rows must lie between 0 and 1."


def test_higher_is_better_not_negated():
    X = np.arange(10.0).reshape(-1, 1)
    y = X.ravel() + 5.0
    perfect = Ridge(alpha=1e-9).fit(X, y)
    assert within_10pct_scorer()(perfect, X, y) == pytest.approx(1.0), "a perfect model must score +1.0: use greater_is_better=True (a negated score would be -1.0)."


def test_works_in_cross_val_score_and_grid_search(cars):
    X = cars[["year", "owners"]].to_numpy(dtype=float)
    y = cars["price_lakh"].to_numpy()
    cv = KFold(3, shuffle=True, random_state=0)
    scores = cross_val_score(Ridge(), X, y, cv=cv, scoring=within_10pct_scorer())
    assert scores.shape == (3,) and (scores >= 0).all(), "scores are shares between 0 and 1."
    gs = GridSearchCV(DummyRegressor(), {"strategy": ["mean", "median"]}, scoring=within_10pct_scorer(), cv=cv).fit(X, y)
    assert gs.best_score_ == pytest.approx(gs.cv_results_["mean_test_score"].max()), "grid search must pick the HIGHEST scorer value."
