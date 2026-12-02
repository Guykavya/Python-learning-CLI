## Hint 1

Two standard errors, two uses: the test statistic is computed **under the null** (one pooled rate), the interval is computed **without** assuming the null (each arm's own rate). Which one goes with which?

## Hint 2

```text
z = (p_t - p_c) / sqrt(pooled (1 - pooled) (1/n_c + 1/n_t));  p = 2 * norm.sf(|z|)
se = sqrt(p_c (1 - p_c)/n_c + p_t (1 - p_t)/n_t);  ci = diff -/+ norm.ppf(1 - alpha/2) * se
```
