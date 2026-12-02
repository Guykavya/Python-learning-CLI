# Inverse propensity weighting

Chapter section 11.5. The **propensity score** `e(x) = P(T = 1 | X = x)` is the probability of being treated given the covariates. Weight each unit by the inverse of the probability of the treatment it **received**, `w = T/e + (1−T)/(1−e)`: this builds a pseudo-population in which treatment is independent of the covariates.

Write:

1. `wsmd(x, t, w)`: the **weighted standardised mean difference** of the array `x` between the treated (`t == 1`) and the untreated: `(weighted mean_t − weighted mean_c) / sqrt((var_t + var_c) / 2)`, where the two variances are the **unweighted** `ddof=1` variances of each group (as in the chapter).
2. `ipw_effect(df, treatment, outcome, confounders, clip=0.01)`: fit `LogisticRegression(C=1e6, max_iter=2000)` of the treatment on the confounders; the propensity `e` = the predicted probability, **clipped to `[clip, 1 − clip]`**; the weights `w` as above; and return a dict with
   - `effect`: weighted mean outcome of the treated minus weighted mean outcome of the untreated (`np.average(..., weights=...)`);
   - `ess`: the **effective sample size** `(Σw)² / Σw²`;
   - `max_weight`;
   - `smd_before` and `smd_after`: dicts `{confounder: SMD}` unweighted (`w = 1`) and with the weights.

The tests check on data with a known effect of +5 that the estimate is within 15% of the truth, that all weighted SMDs are below 0.1 (they were above 0.4 before), and that the effective sample size is clearly smaller than `n`: weighting costs information.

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
