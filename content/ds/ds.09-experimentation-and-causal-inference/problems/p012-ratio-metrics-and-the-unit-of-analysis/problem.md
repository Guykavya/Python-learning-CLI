# Ratio metrics and the unit of analysis

Chapter section 5.2. "Click-through rate" is clicks divided by impressions. If **users** are randomised, the independent units are users, not impressions: a user with 500 impressions is one observation, not 500. Treating every impression as independent gives a standard error that is far too small and a false-positive rate far above 5%.

Write `ratio_metric_se(clicks, views)` for two arrays with **one entry per user** (`clicks[i]` and `views[i]`). Return `(R, se)`:

- `R = sum(clicks) / sum(views)`;
- the **delta-method** standard error of `R`:
  `se = sqrt( ( Var(C) − 2R·Cov(C, V) + R²·Var(V) ) / n ) / mean(V)`, with sample variances and covariance (`ddof=1`) and `n` the number of users.

The tests compare it with a **bootstrap over users** (resampling whole users with replacement) within 15%, check that the naive impression-level error `sqrt(R(1−R)/Σviews)` is clearly too small on users with very different activity, and check a hand-computed example.

## Example

```text
clicks = [1, 0, 3], views = [10, 10, 20]:  R = 4/40 = 0.1
Var(C) = 2.333, Var(V) = 33.33, Cov(C, V) = 8.333 -> numerator 2.333 - 2(0.1)(8.333) + 0.01(33.33) = 1.0
se = sqrt(1.0 / 3) / 13.333 = 0.0433
```
