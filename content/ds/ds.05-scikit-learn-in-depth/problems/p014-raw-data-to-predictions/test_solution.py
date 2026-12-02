import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline

from solution import full_pipeline


def test_it_is_one_pipeline_ending_in_a_ridge():
    pipe = full_pipeline()
    assert isinstance(pipe, Pipeline), "return one Pipeline object."
    assert type(pipe.steps[-1][1]).__name__ == "Ridge", "the last step must be a Ridge model."
    assert not hasattr(pipe.steps[-1][1], "coef_"), "return it unfitted."


def test_fit_and_predict_on_raw_tables(cars):
    X, y = cars
    pipe = full_pipeline().fit(X.iloc[:900], y.iloc[:900])
    pred = pipe.predict(X.iloc[900:])
    assert pred.shape == (300,) and np.isfinite(pred).all(), "predictions must be one finite number per raw row, even where mileage, engine or transmission are missing."


def test_new_categories_do_not_crash(cars):
    X, y = cars
    pipe = full_pipeline().fit(X.iloc[:900], y.iloc[:900])
    new = X.iloc[900:905].copy()
    new.loc[new.index[0], "city"] = "Atlantis"
    new.loc[new.index[1], "brand"] = "Tesla"
    new.loc[new.index[2], "model"] = "TES-9"
    new.loc[new.index[3], ["mileage_km", "engine_cc", "transmission"]] = [np.nan, np.nan, None]
    pred = pipe.predict(new)
    assert np.isfinite(pred).all(), "unseen city, brand and model, and missing values, must give a finite prediction: handle_unknown='ignore' and imputers inside the pipeline."


def test_clearly_beats_the_baseline(cars):
    X, y = cars
    cv = KFold(3, shuffle=True, random_state=0)
    mae = lambda m: -cross_val_score(m, X, y, cv=cv, scoring="neg_mean_absolute_error").mean()
    base, got = mae(DummyRegressor()), mae(full_pipeline())
    assert got < 0.7 * base, f"CV MAE {got:.2f} lakh against {base:.2f} for the mean-price baseline: it should be below 70% of it. Check that numbers and categories are both used."


def test_preprocessing_is_inside_the_pipeline(cars):
    X, y = cars
    a = full_pipeline().fit(X.iloc[:900], y.iloc[:900]).predict(X.iloc[900:])
    b = full_pipeline().fit(X.iloc[:900], y.iloc[:900]).predict(X.iloc[900:])
    np.testing.assert_allclose(a, b, err_msg="two fits on the same rows must give identical predictions (no hidden randomness).")
