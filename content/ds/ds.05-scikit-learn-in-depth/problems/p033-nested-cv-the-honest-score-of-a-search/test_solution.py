import numpy as np
import pytest
from sklearn.model_selection import KFold, cross_val_score

from conftest import cached, make_search
from solution import nested_cv_score


def test_keys_and_consistency(noise):
    seed, X, y = noise
    out = cached(("sol", seed), lambda: nested_cv_score(make_search(seed), X, y, KFold(5, shuffle=True, random_state=100 + seed)))
    assert set(out) == {"inner_best", "nested", "optimism"}, "return the three keys inner_best, nested, optimism."
    assert out["optimism"] == pytest.approx(out["inner_best"] - out["nested"]), "optimism = inner_best - nested."


def test_values_match_the_definitions(noise):
    seed, X, y = noise
    outer = KFold(5, shuffle=True, random_state=100 + seed)
    out = cached(("sol", seed), lambda: nested_cv_score(make_search(seed), X, y, outer))
    want_inner = cached(("inner", seed), lambda: make_search(seed).fit(X, y).best_score_)
    want_nested = cached(("nested", seed), lambda: cross_val_score(make_search(seed), X, y, cv=outer).mean())
    assert out["inner_best"] == pytest.approx(want_inner), "inner_best is the best_score_ of the search fitted on all rows."
    assert out["nested"] == pytest.approx(want_nested), "nested = the mean over the outer folds of the score of a search that was run from scratch on each outer training part."


def test_the_search_wins_by_luck_on_noise(noise):
    seed, X, y = noise
    out = cached(("sol", seed), lambda: nested_cv_score(make_search(seed), X, y, KFold(5, shuffle=True, random_state=100 + seed)))
    assert out["nested"] < out["inner_best"] - 0.02, f"on pure noise the nested score ({out['nested']:.3f}) must be clearly below the search's own best score ({out['inner_best']:.3f})."
    assert out["nested"] < 0.05, "no model can predict pure noise: the honest R2 is about zero or below."


def test_the_given_search_is_not_fitted_by_the_function(noise):
    seed, X, y = noise
    s = make_search(seed)
    nested_cv_score(s, X[:30], y[:30], KFold(3, shuffle=True, random_state=100 + seed))
    assert not hasattr(s, "best_score_"), "work on clones: the search you were given must stay unfitted."
