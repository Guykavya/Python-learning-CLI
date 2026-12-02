# Regression adjustment

Chapter sections 11.3 and 11.4. Customers **choose** to subscribe to a premium plan. Richer and older customers subscribe more **and** spend more anyway, so the naive difference between subscribers and the rest is biased upwards. If we have **measured all the confounders** and the outcome model is right, including them in a regression removes the bias: the coefficient on the treatment estimates the effect.

Write `adjusted_effect(df, treatment, outcome, confounders)`: `df` is a DataFrame, `treatment` and `outcome` are column names (the treatment is 0/1), `confounders` a list of column names. Fit `statsmodels` OLS of the outcome on a constant, the treatment and the confounders, with **heteroskedasticity-robust (`HC1`) standard errors**, and return a dict with `effect` (the treatment coefficient), `se`, `ci_low` and `ci_high` (95%, `conf_int()`).

The tests use data with a known true effect of **+5**: the adjusted estimate must recover it within its interval, while the naive difference in means is far off. They also show the limit: with an **unmeasured** confounder the adjusted estimate is still biased.

<details><summary>The observational data the tests use (chapter section 11.3; the true effect is +5)</summary>

```python
def make_observational(n=20_000, seed=31, hidden=False):
    """Customers choose a premium plan; richer and older customers choose it more and also spend more. TRUE effect = +5."""
    r = np.random.default_rng(seed)
    age = r.normal(40, 10, n)
    income = r.lognormal(10.5, 0.4, n)
    z_inc, z_age = (np.log(income) - 10.5) / 0.4, (age - 40) / 10
    enthusiasm = r.normal(0, 1, n)
    logit = -0.4 + 1.2 * z_inc + 0.6 * z_age + (1.0 * enthusiasm if hidden else 0.0)
    T = (r.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    Y = 50 + 9 * z_inc + 4 * z_age + (6 * enthusiasm if hidden else 0.0) + 5.0 * T + r.normal(0, 8, n)
    return pd.DataFrame({"T": T, "Y": Y, "z_inc": z_inc, "z_age": z_age})
```

</details>
