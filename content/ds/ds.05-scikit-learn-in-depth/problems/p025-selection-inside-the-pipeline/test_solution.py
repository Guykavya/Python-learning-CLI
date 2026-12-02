import numpy as np
from sklearn.feature_selection import SelectKBest
from sklearn.model_selection import KFold, cross_val_score
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from conftest import make_spy
from solution import selected_pipeline


def test_steps_and_names():
    p = selected_pipeline(4)
    kinds = [type(s).__name__ for _, s in p.steps]
    assert kinds == ["StandardScaler", "SelectKBest", "Ridge"], f"steps in order: scaler, selector, model; got {kinds}."
    assert p.get_params()["selectkbest__k"] == 4, "pass k to SelectKBest and build the pipeline with make_pipeline (step name 'selectkbest')."


def test_selection_sees_only_the_training_part_of_each_fold(planted):
    X, y = planted
    log = []
    cross_val_score(selected_pipeline(3, score_func=make_spy(log)), X, y, cv=KFold(3, shuffle=True, random_state=0))
    assert log == [200, 200, 200], f"the selector was shown {log} rows: in 3-fold CV on 300 rows it must be fitted three times on 200 training rows each (selection is a learning step: keep it inside the pipeline)."


def test_selection_on_the_whole_table_is_what_a_full_fit_does(planted):
    X, y = planted
    log = []
    selected_pipeline(3, score_func=make_spy(log)).fit(X, y)
    assert log == [300], "a plain fit shows the selector all 300 rows exactly once."


def test_finds_the_signal_columns(planted):
    X, y = planted
    p = selected_pipeline(3).fit(X, y)
    chosen = set(p.named_steps["selectkbest"].get_support(indices=True))
    assert chosen == {0, 1, 2}, f"with k=3 the three informative columns should be selected; got {sorted(chosen)}."
    assert p.score(X, y) > 0.95, "the Ridge on the three selected columns should explain nearly everything."
