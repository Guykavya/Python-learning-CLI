import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from solution import constrained_model, violations

import numpy as np
import pandas as pd


def make_credit(n=3000, seed=0):
    r = np.random.default_rng(seed)
    age = np.clip(r.normal(42, 12, n), 21, 75)
    income = np.exp(r.normal(10.9, 0.45, n)) * (1 + 0.004 * (age - 42))
    region = r.choice([0, 1, 2, 3], n, p=[.35, .30, .20, .15])
    income = income * np.array([1.12, 1.0, 0.88, 0.78])[region]
    employment_years = np.clip(r.gamma(2.2, 3.0, n) * (age / 42), 0, 45)
    debt_ratio = np.clip(r.beta(2.2, 4.5, n), 0.01, 0.95)
    utilisation = np.clip(r.beta(2.0, 3.2, n), 0.0, 1.0)
    delinquencies = r.poisson(0.15 + 1.4 * utilisation ** 2)
    history = np.clip(r.gamma(3.0, 3.0, n) + 0.12 * (age - 21), 0.5, 40)
    inquiries = r.poisson(1.0 + 1.3 * utilisation)
    loan_amount = income * r.uniform(0.15, 1.1, n)
    logit = (-3.9 + 4.2 * utilisation ** 2 + 1.1 * np.log1p(delinquencies) + 2.2 * debt_ratio
             - 0.9 * np.log(income / 55_000) - 0.045 * history - 0.02 * employment_years
             + 0.45 * (inquiries > 3) + 1.8 * ((utilisation > 0.7) & (debt_ratio > 0.4)) + 0.6 * (loan_amount / income))
    default = (r.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    df = pd.DataFrame(dict(age=age, income=income, employment_years=employment_years, debt_ratio=debt_ratio, utilisation=utilisation,
                           delinquencies=delinquencies, credit_history_years=history, inquiries=inquiries, loan_amount=loan_amount, region=region))
    return df, default


CORE = ["age", "income", "employment_years", "debt_ratio", "utilisation", "delinquencies", "credit_history_years", "inquiries", "loan_amount", "region"]


INCREASING = ["utilisation", "delinquencies", "debt_ratio", "inquiries"]
DECREASING = ["income", "credit_history_years", "employment_years"]


@pytest.fixture(scope="module")
def world():
    df, y = make_credit(3000, 0)
    Xtr, Xte, ytr, yte = train_test_split(df, y, test_size=0.3, random_state=0, stratify=y)
    free = HistGradientBoostingClassifier(max_iter=50, random_state=0).fit(Xtr, ytr)
    mono = constrained_model(Xtr, ytr, INCREASING, DECREASING)
    return Xtr, Xte, yte, free, mono


class Falling:
    """P(default) falls as column a rises."""
    def predict_proba(self, d):
        p = 1 / (1 + np.exp(d["a"].to_numpy()))
        return np.column_stack([1 - p, p])


def test_violations_on_a_model_with_a_known_direction():
    X = pd.DataFrame({"a": np.linspace(-2, 2, 40), "b": np.zeros(40)})
    grid = np.linspace(-2, 2, 9)
    assert violations(Falling(), "a", grid, X, direction=1) == 1.0, "the probability falls as a rises: every row violates `increasing`."
    assert violations(Falling(), "a", grid, X, direction=-1) == 0.0, "no row violates `decreasing`."
    assert violations(Falling(), "b", grid, X, direction=1) == 0.0, "column b is not used: the probability is flat (a difference of 0 is not a violation)."


def test_violations_sample_size_is_capped_by_the_data():
    X = pd.DataFrame({"a": np.linspace(-2, 2, 7), "b": np.zeros(7)})
    assert violations(Falling(), "a", np.linspace(-2, 2, 5), X, direction=1, n=300) == 1.0, "with fewer than n rows use all of them (n = min(n, len(X)))."


def test_the_free_model_breaks_the_rules_and_the_constrained_one_does_not(world):
    Xtr, Xte, yte, free, mono = world
    g_del = np.linspace(Xtr["delinquencies"].min(), Xtr["delinquencies"].max(), 12)
    g_inc = np.linspace(Xtr["income"].quantile(.02), Xtr["income"].quantile(.98), 12)
    assert violations(free, "delinquencies", g_del, Xte, 1) > 0.05 and violations(free, "income", g_inc, Xte, -1) > 0.3, "(sanity) the free model really does break the rules on this data."
    assert violations(mono, "delinquencies", g_del, Xte, 1) == 0.0, "more delinquencies must never lower the predicted risk: the constraint list may be in the wrong column order."
    assert violations(mono, "income", g_inc, Xte, -1) == 0.0, "higher income must never raise the predicted risk."
    for f in ["utilisation", "debt_ratio", "inquiries"]:
        g = np.linspace(Xtr[f].min(), Xtr[f].max(), 12)
        assert violations(mono, f, g, Xte, 1) == 0.0, f"{f} is constrained to be increasing."
    for f in ["credit_history_years", "employment_years"]:
        g = np.linspace(Xtr[f].quantile(.02), Xtr[f].quantile(.98), 12)
        assert violations(mono, f, g, Xte, -1) == 0.0, f"{f} is constrained to be decreasing."


def test_constraints_cost_little_accuracy(world):
    Xtr, Xte, yte, free, mono = world
    auc_free = roc_auc_score(yte, free.predict_proba(Xte)[:, 1])
    auc_mono = roc_auc_score(yte, mono.predict_proba(Xte)[:, 1])
    assert auc_mono > auc_free - 0.03, f"correct domain knowledge should cost almost nothing: free {auc_free:.3f}, constrained {auc_mono:.3f}."
    assert isinstance(mono, HistGradientBoostingClassifier) and hasattr(mono, "predict_proba"), "return a HistGradientBoostingClassifier (with monotonic_cst set) that can give probabilities."


def test_a_feature_in_both_lists_is_an_error(world):
    Xtr = world[0]
    with pytest.raises(ValueError):
        constrained_model(Xtr, np.zeros(len(Xtr), dtype=int), ["income"], ["income"])
