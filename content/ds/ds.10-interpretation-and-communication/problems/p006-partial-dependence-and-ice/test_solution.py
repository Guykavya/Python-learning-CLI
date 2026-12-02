import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import partial_dependence

from solution import ice, partial_dependence_manual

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


class Linear:
    """P(class 1) = 0.1 a + 0.2 b (a made-up 'model' with an exact answer)."""
    def predict_proba(self, d):
        p = 0.1 * d["a"].to_numpy() + 0.2 * d["b"].to_numpy()
        return np.column_stack([1 - p, p])


def test_hand_example():
    X = pd.DataFrame({"a": [0.0, 2.0], "b": [1.0, 3.0]})
    c = ice(Linear(), X, "a", np.array([0.0, 10.0]))
    assert c.shape == (2, 2) and np.allclose(c, [[0.2, 1.2], [0.6, 1.6]]), "row 0: 0.1 a + 0.2 * 1 for a = 0 and 10; row 1 uses its own b = 3."
    assert np.allclose(partial_dependence_manual(Linear(), X, "a", np.array([0.0, 10.0])), [0.4, 1.4]), "the partial dependence is the mean of the ICE curves."


def test_the_data_is_not_modified():
    X = pd.DataFrame({"a": [0.0, 2.0], "b": [1.0, 3.0]})
    before = X.copy()
    ice(Linear(), X, "a", np.array([5.0]))
    partial_dependence_manual(Linear(), X, "b", np.array([5.0]))
    assert X.equals(before), "copy X before setting the feature."


@pytest.fixture(scope="module")
def fitted():
    df, y = make_credit(1500, 1)
    return HistGradientBoostingClassifier(max_iter=50, random_state=0).fit(df, y), df


def test_agrees_with_scikit_learn(fitted):
    m, df = fitted
    for feat in ["utilisation", "income"]:
        sk = partial_dependence(m, df, [feat], kind="average", grid_resolution=8, method="brute", response_method="predict_proba")
        grid = sk["grid_values"][0]
        ours = partial_dependence_manual(m, df, feat, grid)
        assert ours.shape == (len(grid),) and np.allclose(ours, sk["average"][0], atol=1e-9), f"{feat}: the average prediction with the feature set to each grid value."
    ind = partial_dependence(m, df, ["utilisation"], kind="individual", grid_resolution=8, method="brute", response_method="predict_proba")
    c = ice(m, df, "utilisation", ind["grid_values"][0])
    assert c.shape == (len(df), 8) and np.allclose(c, ind["individual"][0], atol=1e-9), "one curve per row, rows in the original order."


def test_ice_curves_can_differ_from_their_average(fitted):
    m, df = fitted
    grid = np.linspace(0.05, 0.95, 10)
    c = ice(m, df, "utilisation", grid)
    assert np.allclose(c.mean(axis=0), partial_dependence_manual(m, df, "utilisation", grid)), "the partial dependence is the average of the ICE curves over the rows at each grid value."
    assert c.std(axis=0).max() > 0.05, "ICE curves differ from borrower to borrower (an interaction), which the average hides."
