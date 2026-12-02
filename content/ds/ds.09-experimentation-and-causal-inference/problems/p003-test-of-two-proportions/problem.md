# Test of two proportions

Chapter section 3.1. Conversion is a yes/no per user, so each arm is a count of successes `x` out of `n`. With `p̂_c = x_c / n_c` and `p̂_t = x_t / n_t`:

- the **z-test** of "no difference" uses the **pooled** rate `p̂ = (x_c + x_t) / (n_c + n_t)`: `z = (p̂_t − p̂_c) / sqrt(p̂(1 − p̂)(1/n_c + 1/n_t))`, p-value `2 · P(Z > |z|)` (normal distribution);
- the **confidence interval** of the difference uses the **unpooled** standard error `sqrt(p̂_c(1 − p̂_c)/n_c + p̂_t(1 − p̂_t)/n_t)` (we no longer assume the null): `diff ± z_{1−α/2} · se`.

Write `two_prop_test(x_c, n_c, x_t, n_t, alpha=0.05)` returning a dict with the keys `p_control`, `p_treatment`, `diff` (treatment minus control), `relative_lift` (`diff / p_control`), `z`, `p_value`, `ci_low`, `ci_high`.

Raise `ValueError` if a count is negative, larger than its `n`, or an `n` is not positive. If the pooled rate is 0 or 1 (no variation at all), return `z = 0.0` and `p_value = 1.0`.

The tests compare with `statsmodels` (`proportions_ztest` and `confint_proportions_2indep(method="wald")`).

## Example

```text
two_prop_test(1000, 10_000, 1060, 10_000)  ->  diff 0.006, z 1.396, p_value 0.163, 95% CI [-0.0024, +0.0144]
```
