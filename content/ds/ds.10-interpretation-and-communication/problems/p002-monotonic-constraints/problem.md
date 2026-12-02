# Monotonic constraints

Chapter section 3.3. Experts know directions: more delinquencies must never make a borrower *safer*; higher income must never raise the risk. A free-form boosted model can break that on noisy regions of the data. `HistGradientBoostingClassifier` accepts `monotonic_cst`: one entry per column, in column order, `+1` (the prediction may not fall as the feature rises), `-1` (may not rise) or `0` (free).

Write two functions.

1. `constrained_model(X, y, increasing, decreasing)`: `X` is a DataFrame, `increasing` and `decreasing` are lists of column names. Build the constraint list **in the column order of `X`**, fit `HistGradientBoostingClassifier(max_iter=50, random_state=0, monotonic_cst=...)` and return it. A column named in both lists is an error: `raise ValueError`.
2. `violations(model, feature, grid, X, direction=1, n=300, seed=0)`: the **share** of sampled rows for which the predicted probability moves the **wrong way** when only `feature` increases along `grid` (an increasing array). Draw `min(n, len(X))` rows without replacement with `np.random.default_rng(seed).choice(len(X), n, replace=False)`. For each row, copy it once per grid value, set the feature to the grid values, call `model.predict_proba(DataFrame)` and look at the successive differences `np.diff(p)`. With `direction=+1` a row **violates** if any difference is below `-1e-9`; with `direction=-1` if any difference is above `+1e-9` (that is `direction * np.diff(p) < -1e-9`).

## Example

A model whose probability falls as `a` rises, checked with `direction=+1` (risk should not fall), has violations `1.0`; with `direction=-1` it has `0.0`.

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
