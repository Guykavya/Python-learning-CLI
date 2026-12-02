## Hint 1

You need the **expected** count of each arm under the planned ratio: the total split by the share. Which `scipy.stats` function compares observed with expected counts?

## Hint 2

```text
total = n_c + n_t;  expected = [total * (1 - share), total * share]
chi2, p = stats.chisquare([n_c, n_t], expected)
```
