## Hint 1

`sm.add_constant` adds the intercept column; the design matrix is the treatment plus the confounders. What is the interpretation of the coefficient on the treatment column when the confounders are in the model? Which `cov_type` gives robust standard errors?

## Hint 2

```text
X = add_constant(df[[treatment] + confounders]);  fit = OLS(df[outcome], X).fit(cov_type="HC1")
effect = fit.params[treatment];  se = fit.bse[treatment];  ci = fit.conf_int().loc[treatment]
```
