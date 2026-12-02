# Explainable credit-risk report

Chapter section 11 (the module project, `explain_toolkit`). This problem is the module's `build` assessment. Assemble your own toolkit into one function that produces the **report for the board**, from code: no number typed by hand.

`credit_report(model, X_train, X_test, y_test, applicant_ids, cfg)` where

- `model`: a fitted `HistGradientBoostingClassifier` (it has `predict_proba` and `decision_function`, the log-odds);
- `X_train`, `X_test`: DataFrames with the same columns; `y_test`: the 0/1 outcomes of `X_test` (same row order); `applicant_ids`: a list of **row labels (index values) of `X_test`** to explain;
- `cfg`: a dict with `cutoff` (approve when the probability is below it), `texts` (`{feature: plain-language reason}`), `forbidden` (features that must never appear in a reason), `actionable` (`{feature: lowest allowed value}` for the counterfactual), `group_column` (the column used for the group table), `n_background` (rows of the background sample, default 50), `k` (number of reasons, default 3), `max_features` (counterfactual, default 2), `steps` (default 9) and `seed` (default 0).

Return a `dict` with these keys:

1. `"auc"`: `{"pairs": ..., "sklearn": ...}`: the AUC of the model on the test set computed by **pairs** (the share of (defaulter, non-defaulter) pairs in which the defaulter has the higher probability; ties count one half, so use the rank formula) and by `roc_auc_score`; they must agree.
2. `"importance"`: the global **SHAP importance** (mean `|φ|` in log-odds, a `Series` sorted from largest to smallest) over a sample of **30** test rows chosen with `np.random.default_rng(seed).choice(len(X_test), 30, replace=False)`.
3. `"groups"`: a `dict {group value: {"n", "approval_rate", "good_declined", "defaulters_approved", "mean_predicted", "default_rate"}}` at the cutoff (declined when `p >= cutoff`); `good_declined` is among the `y = 0`, `defaulters_approved` among the `y = 1`.
4. `"applicants"`: `{id: {"probability", "decision": "approve"|"decline", "reasons": [...], "counterfactual": ...}}`. For a **declined** applicant: `reasons` = `reason_codes` from the **exact Shapley values of the log-odds** (background = `n_background` rows of `X_train` sampled with the same `seed`), top `k` risk-increasing permitted features (never a `forbidden` one), each as `(name, text, contribution)`; `counterfactual` = `{"changes": {name: (old, new)}, "new_probability": p1}` from the counterfactual search (`scale` = the standard deviations of `X_train`) or `None` when nothing reaches the cutoff. For an **approved** applicant: `reasons = []` and `counterfactual = None`.
5. `"efficiency_error"`: the largest `|Σφ + base − log-odds|` over the explained rows (the importance sample and the applicants): the Shapley values must add up, so this is `< 1e-6`.

Paste your own solutions of the earlier problems into `solution.py` (p010, p013, p015, p017 and a pair-based AUC): the tests import **only** `credit_report`.

## What to hand in besides the tests (chapter section 11.6)

The report printed as one page of plain language generated from the dict, a paragraph on what the explanations cannot support, and a check that your reason codes never contain the sensitive feature.

<details><summary>The credit data the tests use (chapter section 2.1, without the two decoy columns)</summary>

```python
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
```

</details>
