import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import RobustScaler, StandardScaler

from solution import tune_ridge


def table(cars):
    X = cars[["year", "mileage_km", "owners"]].fillna(cars["mileage_km"].median()).to_numpy(dtype=float)
    return X, cars["price_lakh"].to_numpy()


def test_nine_candidates_and_the_right_grid(cars):
    X, y = table(cars)
    cv = list(KFold(3, shuffle=True, random_state=0).split(X))
    s = tune_ridge(X, y, cv)
    assert len(s.cv_results_["params"]) == 9, "3 scalers x 3 alphas = 9 candidates."
    assert set(s.best_params_) == {"scale", "ridge__alpha"}, "grid keys: 'scale' (the step itself) and 'ridge__alpha'."
    assert s.n_splits_ == 3, "use the cv you were given."


def test_best_score_matches_a_manual_loop(cars):
    X, y = table(cars)
    cv = list(KFold(3, shuffle=True, random_state=0).split(X))
    s = tune_ridge(X, y, cv)
    best = -np.inf
    for sc in [StandardScaler(), RobustScaler(), "passthrough"]:
        for a in [0.1, 1.0, 10.0]:
            p = Pipeline([("scale", sc), ("ridge", Ridge(alpha=a))])
            best = max(best, cross_val_score(p, X, y, cv=cv, scoring="neg_mean_absolute_error").mean())
    assert abs(s.best_score_ - best) < 1e-9, f"best_score_ {s.best_score_:.5f} differs from the manual loop {best:.5f}: scoring must be neg_mean_absolute_error on the given folds."


def test_it_is_fitted_and_refitted(cars):
    X, y = table(cars)
    cv = list(KFold(3, shuffle=True, random_state=0).split(X))
    s = tune_ridge(X, y, cv)
    pred = s.predict(X[:5])
    assert pred.shape == (5,) and np.isfinite(pred).all(), "the returned object must be fitted with refit=True (best pipeline refitted on all rows)."
    assert isinstance(s.best_estimator_, Pipeline), "best_estimator_ must be a Pipeline: put the preprocessing and the Ridge model inside one pipeline."
