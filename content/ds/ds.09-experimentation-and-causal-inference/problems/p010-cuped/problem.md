# CUPED

Chapter section 5.1. Users differ hugely *before* they see your change (heavy spenders spend a lot in both arms): that between-user variance is noise to the experiment. If every user has a **pre-experiment** measurement `x` (last month's spend), subtract the part of `y` that `x` predicts:

```text
θ = Cov(y, x) / Var(x)            y_adj = y − θ · (x − mean(x))
```

`θ` is computed on the **pooled** data of both arms. The adjusted metric has the same expected treatment effect (`x` was measured before randomisation, so it is independent of the arm) and a variance smaller by the factor `1 − ρ²`, where `ρ = corr(x, y)`.

Write `cuped(y, x, treated, max_z=3.5)` returning the array `y_adj` (same length as `y`; `treated` is a boolean array). **Safety check:** the covariate must really be pre-treatment. Compute the standardised mean difference of `x` between the arms, `smd = (mean_t − mean_c) / sqrt((var_t + var_c)/2)` (`ddof=1`), and its z-score `z = smd / sqrt(1/n_t + 1/n_c)`. If `|z| > max_z`, raise `ValueError` with a message that contains the word **`pre-treatment`** (the treatment may have changed `x`: adjusting for it would bias the estimate).

The tests check that CUPED is unbiased, that it reduces the standard error by about `sqrt(1 − ρ²)`, that the mean of `y` is preserved, and that a post-treatment covariate is refused.

## Example

```text
x ~ N(100, 30), y = 0.7 (x − 100) + noise, true effect +2:   raw effect SD 0.97, CUPED effect SD 0.69  (variance halved)
```
