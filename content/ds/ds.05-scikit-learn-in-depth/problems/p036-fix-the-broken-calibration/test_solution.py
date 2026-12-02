import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.model_selection import train_test_split

from conftest import ece
from solution import calibrated_model


def test_it_runs_and_returns_probabilities(split):
    seed, Xa, Xt, ya, yt = split
    cal = calibrated_model(Xa, ya, seed=seed)
    assert isinstance(cal, CalibratedClassifierCV), "return the fitted CalibratedClassifierCV."
    p = cal.predict_proba(Xt)
    assert p.shape == (len(Xt), 2) and np.allclose(p.sum(axis=1), 1.0), "predict_proba must give two probability columns."


def test_the_model_is_frozen_and_was_fitted_on_the_fitting_part(split):
    seed, Xa, Xt, ya, yt = split
    cal = calibrated_model(Xa, ya, seed=seed)
    inner = cal.estimator
    assert isinstance(inner, FrozenEstimator), "wrap the already fitted model in FrozenEstimator: calibration must not refit it."
    Xf, Xc, yf, yc = train_test_split(Xa, ya, test_size=0.3, random_state=seed, stratify=ya)
    expected = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.3, early_stopping=False, random_state=seed).fit(Xf, yf)
    np.testing.assert_allclose(inner.estimator.predict_proba(Xt), expected.predict_proba(Xt), err_msg="the boosting model must be fitted on the 70% fitting part only (not on all training rows, and not on the calibration part).")


def test_calibration_error_is_clearly_lower_than_the_raw_model(split):
    seed, Xa, Xt, ya, yt = split
    Xf, Xc, yf, yc = train_test_split(Xa, ya, test_size=0.3, random_state=seed, stratify=ya)
    raw = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.3, early_stopping=False, random_state=seed).fit(Xf, yf)
    raw_ece = ece(yt, raw.predict_proba(Xt)[:, 1])
    cal_ece = ece(yt, calibrated_model(Xa, ya, seed=seed).predict_proba(Xt)[:, 1])
    assert cal_ece < 0.08, f"ECE on new data is {cal_ece:.3f}; a model calibrated on separate rows is below 0.08 (the raw model has {raw_ece:.3f}). Calibrating on the rows the model was trained on does not help."
    assert cal_ece < 0.5 * raw_ece, "calibration must clearly improve on the raw model (at least half the error): calibrate on rows the model did not train on."
