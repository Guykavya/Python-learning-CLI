# Doubly robust estimation

Chapter section 11.6. Regression adjustment needs the **outcome model** to be right; IPW needs the **propensity model** to be right. The **augmented IPW (AIPW)** estimator combines them and is consistent if **either** is right.

Write `aipw_effect(df, treatment, outcome, outcome_cols, propensity_cols, clip=0.01)` returning the estimated average treatment effect as a float:

1. **Propensity**: `e` from `LogisticRegression(C=1e6, max_iter=2000)` of the treatment on `propensity_cols`, clipped to `[clip, 1 − clip]`.
2. **Outcome models**: two OLS regressions (with a constant) on `outcome_cols`, one fitted on the **treated** units only and one on the **untreated** only; `mu1` and `mu0` are their predictions for **every** unit.
3. `effect = mean( mu1 − mu0 + T·(Y − mu1)/e − (1 − T)·(Y − mu0)/(1 − e) )`.

The two column lists are separate on purpose, so that the tests can **deliberately misspecify** one model by leaving out a confounder (the age score). The tests check that the estimate stays close to the true +5 when the outcome model is wrong, and also when the propensity model is wrong, while the single-model estimators (plain regression, IPW) are far off in the same situations.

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
