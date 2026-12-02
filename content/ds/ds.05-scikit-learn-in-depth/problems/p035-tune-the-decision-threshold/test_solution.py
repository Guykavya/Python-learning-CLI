import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import TunedThresholdClassifierCV

from solution import tuned_threshold


def test_returns_the_fitted_wrapper_with_a_new_threshold(rare):
    seed, X, y = rare
    t = tuned_threshold(LogisticRegression(), X, y, random_state=seed)
    assert isinstance(t, TunedThresholdClassifierCV), "return the TunedThresholdClassifierCV object, fitted."
    assert 0.05 < t.best_threshold_ < 0.45, f"threshold {t.best_threshold_:.3f}: with about 10% positives the F1-optimal cut is well below 0.5."


def test_predict_uses_the_tuned_threshold(rare):
    seed, X, y = rare
    t = tuned_threshold(LogisticRegression(), X, y, random_state=seed)
    proba = t.estimator_.predict_proba(X)[:, 1]
    np.testing.assert_array_equal(t.predict(X), (proba >= t.best_threshold_).astype(int), err_msg="predict must cut the probability at best_threshold_.")


def test_f1_is_better_than_at_one_half(rare):
    seed, X, y = rare
    t = tuned_threshold(LogisticRegression(), X, y, random_state=seed)
    plain = LogisticRegression().fit(X, y)
    assert f1_score(y, t.predict(X)) > f1_score(y, plain.predict(X)) + 0.03, "F1 with the tuned threshold must be clearly higher than with the default 0.5."


def test_other_metrics_are_passed_on(rare):
    seed, X, y = rare
    t = tuned_threshold(LogisticRegression(), X, y, scoring="balanced_accuracy", random_state=seed)
    assert t.best_threshold_ < 0.4, "balanced accuracy on a rare class also wants a threshold below 0.5: pass the scoring argument on."
    assert t.scoring == "balanced_accuracy", "the scoring name must be stored on the tuned model as given."
