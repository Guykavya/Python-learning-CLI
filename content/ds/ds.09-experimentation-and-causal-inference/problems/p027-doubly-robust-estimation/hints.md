## Hint 1

The outcome part `mu1 − mu0` is the regression estimate; the two correction terms add back the **residuals** of the treated and untreated units, inversely weighted by the propensity. If the outcome model were perfect, what would the residual terms average to? If the outcome model is wrong, what does the weighting do to them?

## Hint 2

```text
e = clip(logistic(propensity_cols), clip, 1-clip)
mu1 = OLS on treated only (outcome_cols) predicted for everyone; mu0 likewise on untreated
effect = mean(mu1 - mu0 + T (Y - mu1)/e - (1 - T)(Y - mu0)/(1 - e))
```
