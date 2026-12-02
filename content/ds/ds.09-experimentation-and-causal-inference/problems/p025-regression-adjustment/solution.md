## Approach

Within groups of customers who look the same on the measured confounders, treatment is (assumed to be) as good as random, so comparing them removes the confounding. In a linear model the treatment coefficient is the average of those within-group comparisons. Two assumptions carry the whole result: **no unmeasured confounding** and a **correctly specified outcome model**; neither can be tested from the data alone.

## Code

```python
import statsmodels.api as sm


def adjusted_effect(df, treatment, outcome, confounders):
    X = sm.add_constant(df[[treatment] + list(confounders)].astype(float))
    fit = sm.OLS(df[outcome].astype(float), X).fit(cov_type="HC1")
    lo, hi = fit.conf_int().loc[treatment]
    return {"effect": float(fit.params[treatment]), "se": float(fit.bse[treatment]), "ci_low": float(lo), "ci_high": float(hi)}
```

## Cost

One regression.

## Another way

The chapter's numbers (40,000 customers): naive 14.83, regression adjustment 4.984 (se 0.093) against the truth 5.0. With an unmeasured "enthusiasm" the adjusted estimate is 10.00 while the oracle that measured it gets 4.99. Domain knowledge (a causal diagram), a sensitivity analysis and, ideally, a design that removes the confounder by construction are the answers.
