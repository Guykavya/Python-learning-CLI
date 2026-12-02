# Heavy-tailed revenue

Chapter section 5.3. Revenue per user is mostly zero with a few huge values. The mean is dominated by those "whales", so the variance is enormous and power is low. One option is to **cap** (winsorise) the metric at a high percentile, decided **in advance**.

Write `winsorised_welch(y_c, y_t, q=0.995, alpha=0.05)`:

1. `cap` = the `q`-quantile (`np.quantile`, default linear interpolation) of the **pooled** values of both arms (never one cap per arm: a cap computed per arm would treat the arms differently);
2. replace every value above `cap` by `cap` in **both** arms (`np.minimum`);
3. run the Welch test of problem p004 on the capped values (include your own `welch`) and return its dict with one more key, `"cap"`.

Capping changes what is estimated (the effect on *capped* revenue), so it is a design decision, never something to do after seeing which arm the outliers fall in. The tests use the chapter's revenue generator (8% of users buy, lognormal order values): the standard error of the capped comparison must be well below that of the plain one.

## Example (chapter)

```text
plain means:    diff +0.082, se 0.150
capped at p99.5: diff -0.092, se 0.102   (the experiment cannot see a 5% revenue lift either way: revenue per user is that noisy)
```
