import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from solution import credit_report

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


MONO = {"utilisation": 1, "delinquencies": 1, "debt_ratio": 1, "inquiries": 1, "income": -1, "credit_history_years": -1, "employment_years": -1}
TEXTS = {"utilisation": "high use of credit", "delinquencies": "past late payments", "debt_ratio": "high debt compared with income",
         "income": "low income", "credit_history_years": "short credit history", "inquiries": "many recent credit enquiries",
         "employment_years": "short time in work", "loan_amount": "large loan", "region": "region", "age": "age"}
CFG = {"cutoff": 0.2, "texts": TEXTS, "forbidden": ("region", "age"), "actionable": {"utilisation": 0.05, "debt_ratio": 0.05, "loan_amount": 2_000.0},
       "group_column": "region", "n_background": 40, "k": 3, "max_features": 2, "steps": 8, "seed": 0}


@pytest.fixture(scope="module")
def world():
    df, y = make_credit(3000, 0)
    Xtr, Xte, ytr, yte = train_test_split(df, y, test_size=0.3, random_state=0, stratify=y)
    model = HistGradientBoostingClassifier(max_iter=50, random_state=0, monotonic_cst=[MONO.get(c, 0) for c in Xtr.columns]).fit(Xtr, ytr)
    p = model.predict_proba(Xte)[:, 1]
    order = np.argsort(-p)
    ids = [Xte.index[i] for i in list(order[:4]) + list(order[-2:])]            # four high-risk applicants and two low-risk ones
    rep = credit_report(model, Xtr, Xte, yte, ids, CFG)
    return model, Xtr, Xte, yte, ids, p, rep


def test_the_report_has_every_part(world):
    *_, rep = world
    assert set(rep) == {"auc", "importance", "groups", "applicants", "efficiency_error"}, f"keys: {sorted(rep)}"


def test_the_auc_by_pairs_equals_scikit_learn(world):
    model, Xtr, Xte, yte, ids, p, rep = world
    assert rep["auc"]["sklearn"] == pytest.approx(roc_auc_score(yte, p)) and rep["auc"]["pairs"] == pytest.approx(rep["auc"]["sklearn"], abs=1e-9), "the pair-counting AUC (with ties as one half) must equal the library's."


def test_the_shapley_values_add_up(world):
    *_, rep = world
    assert rep["efficiency_error"] < 1e-6, f"efficiency: contributions + base must equal the model's log-odds (error {rep['efficiency_error']:.2e}); explain the LOG-ODDS (decision_function) with the same background for every term."


def test_the_global_importance_finds_the_rule_and_ignores_nothing_wrongly(world):
    *_, rep = world
    imp = rep["importance"]
    assert isinstance(imp, pd.Series) and imp.is_monotonic_decreasing, "sorted from largest to smallest."
    assert imp.index[0] == "utilisation", f"the known rule weights utilisation most: got {imp.index[0]}."
    assert set(imp.index) == set(TEXTS), "every model feature has an importance."
    assert imp["utilisation"] > 3 * imp["age"], "age has no effect in the rule."


def test_the_group_table_is_consistent(world):
    model, Xtr, Xte, yte, ids, p, rep = world
    gs = rep["groups"]
    assert sorted(gs) == [0, 1, 2, 3] and sum(v["n"] for v in gs.values()) == len(Xte), "the group table needs one entry per region (0 to 3) and the group sizes must add up to all test rows."
    for val, v in gs.items():
        m = (Xte["region"] == val).to_numpy()
        assert v["approval_rate"] == pytest.approx((p[m] < 0.2).mean()), f"region {val}: approval rate at the cutoff (approved when p < 0.2)."
        assert v["default_rate"] == pytest.approx(yte[m].mean()) and v["mean_predicted"] == pytest.approx(p[m].mean()), "default_rate is the mean of the true labels in the group and mean_predicted the mean predicted probability in the group."
        assert v["good_declined"] == pytest.approx((p[m & (yte == 0)] >= 0.2).mean()) and v["defaulters_approved"] == pytest.approx((p[m & (yte == 1)] < 0.2).mean()), "good_declined is the share of non-defaulters declined, defaulters_approved the share of defaulters approved, both at the 0.2 cutoff."


def test_decisions_and_reasons(world):
    model, Xtr, Xte, yte, ids, p, rep = world
    seen_decline = seen_approve = 0
    for aid in ids:
        a = rep["applicants"][aid]
        prob = float(model.predict_proba(Xte.loc[[aid]])[:, 1][0])
        assert a["probability"] == pytest.approx(prob) and a["decision"] == ("approve" if prob < 0.2 else "decline"), "approve when the probability is below the cutoff."
        if a["decision"] == "approve":
            seen_approve += 1
            assert a["reasons"] == [] and a["counterfactual"] is None, "an approved applicant gets no reasons and no counterfactual."
            continue
        seen_decline += 1
        names = [n for n, _, _ in a["reasons"]]
        assert 1 <= len(names) <= 3 and all(c > 0 for _, _, c in a["reasons"]), "reasons are risk-increasing contributions, at most k."
        assert not (set(names) & {"region", "age"}), f"a sensitive feature appeared in a reason code: {names}."
        assert all(t == TEXTS[n] for n, t, _ in a["reasons"]) and [c for *_, c in a["reasons"]] == sorted([c for *_, c in a["reasons"]], reverse=True), "each reason must carry the fixed text of its feature and the reasons must be sorted by contribution, largest first."
    assert seen_decline >= 3 and seen_approve >= 1, "(setup) the chosen applicants include declined and approved ones."


def test_every_counterfactual_crosses_the_cutoff_and_stays_actionable(world):
    model, Xtr, Xte, yte, ids, p, rep = world
    found = 0
    for aid in ids:
        a = rep["applicants"][aid]
        cf = a["counterfactual"]
        if a["decision"] == "decline" and cf is not None:
            found += 1
            x = Xte.loc[aid].copy()
            for n, (old, new) in cf["changes"].items():
                assert n in CFG["actionable"], f"{n} is not actionable."
                assert old == pytest.approx(x[n]) and new < old, "only lower an actionable feature from its current value."
                x[n] = new
            p1 = float(model.predict_proba(pd.DataFrame([x]))[:, 1][0])
            assert p1 < 0.2 and cf["new_probability"] == pytest.approx(p1), "the counterfactual must really bring the model's probability below the cutoff, and report it."
    assert found >= 1, "at least one declined applicant has a way back below the cutoff."
