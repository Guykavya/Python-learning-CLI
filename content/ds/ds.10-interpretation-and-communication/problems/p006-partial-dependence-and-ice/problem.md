# Partial dependence and ICE

Chapter sections 5.1 and 5.2. The **partial dependence** of the prediction on feature `j` at value `v` is the average prediction when `x_j` is set to `v` for **every** row and the other columns stay as they are. **ICE** (individual conditional expectation) keeps one curve per row instead of averaging them.

Write:

- `ice(model, X, feature, grid)`: a 2-D array of shape `(len(X), len(grid))`; entry `[i, k]` is the predicted **probability of class 1** (`model.predict_proba(...)[:, 1]`) for row `i` with `feature` set to `grid[k]`;
- `partial_dependence_manual(model, X, feature, grid)`: a 1-D array of length `len(grid)`; the average of the ICE curves.

`X` is a DataFrame. **Never modify the caller's `X`** (work on a copy). The tests compare your numbers with `sklearn.inspection.partial_dependence` on the same grid.

## Example

```text
f(a, b) = 0.1·a + 0.2·b on rows (a, b) = (0, 1), (2, 3), grid for a = [0, 10]
ICE:  [[0.2, 1.2], [0.6, 1.6]]        PD: [0.4, 1.4]
```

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
