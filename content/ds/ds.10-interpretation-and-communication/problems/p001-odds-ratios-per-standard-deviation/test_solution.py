import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from solution import odds_ratio_table


class Stub:
    def __init__(self, coef):
        self.coef_ = np.array([coef], dtype=float)


def data(n=600, seed=0):
    r = np.random.default_rng(seed)
    return np.column_stack([r.normal(3, 2.0, n), r.normal(0, 0.5, n), r.normal(10, 10.0, n)])


def test_hand_example_and_order():
    X = np.column_stack([np.array([-1.0, 1.0] * 5), np.array([-3.0, 3.0] * 5), np.array([-0.5, 0.5] * 5)])   # sd 1, 3, 0.5
    out = odds_ratio_table(Stub([0.5, 0.0, -2.0]), X, ["a", "b", "c"])
    assert list(out) == ["a", "b", "c"], "keep the order of `names`."
    assert abs(out["a"] - np.exp(0.5)) < 1e-12, "odds ratio per standard deviation = exp(coefficient * sd)."
    assert out["b"] == 1.0, "a zero coefficient means an odds ratio of exactly 1."
    assert abs(out["c"] - np.exp(-1.0)) < 1e-12 and out["c"] < 1, "a negative coefficient gives an odds ratio below 1."


def test_uses_population_sd_not_sample_sd():
    X = np.array([[0.0], [2.0]])                                    # ddof=0 -> sd 1.0 ; ddof=1 -> 1.414
    out = odds_ratio_table(Stub([1.0]), X, ["a"])
    assert abs(out["a"] - np.exp(1.0)) < 1e-12, "use np.std with ddof=0 (the standard deviation StandardScaler uses)."


def test_matches_a_standardised_model_and_accepts_a_dataframe():
    X = data()
    r = np.random.default_rng(1)
    y = (r.random(len(X)) < 1 / (1 + np.exp(-(0.4 * (X[:, 0] - 3) / 2 - 0.9 * X[:, 1] / 0.5 + 0.0 * X[:, 2])))).astype(int)
    raw = LogisticRegression(C=1e6, max_iter=5000).fit(X, y)
    scaled = make_pipeline(StandardScaler(), LogisticRegression(C=1e6, max_iter=5000)).fit(X, y)
    expect = np.exp(scaled[-1].coef_[0])
    out = odds_ratio_table(raw, pd.DataFrame(X, columns=["a", "b", "c"]), ["a", "b", "c"])
    assert np.allclose([out[k] for k in "abc"], expect, rtol=0.03), f"a model on raw columns, read per standard deviation, should agree with a model trained on standardised columns: {out} vs {expect}"
    assert out["b"] < 1 < out["a"], "the planted signs: a up, b down."
