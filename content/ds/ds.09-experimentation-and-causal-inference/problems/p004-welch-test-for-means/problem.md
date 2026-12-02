# Welch test for means

Chapter section 3.2. For a continuous metric (revenue per user, time on page) compare the means. The **Welch** test does not assume equal variances or equal sizes:

```text
v_c = var_c / n_c,  v_t = var_t / n_t           (variances with ddof = 1)
diff = mean_t − mean_c,   se = sqrt(v_c + v_t),   t = diff / se
df = (v_c + v_t)² / ( v_c² / (n_c − 1) + v_t² / (n_t − 1) )          the Welch-Satterthwaite degrees of freedom
p = 2 · P(T_df > |t|),   interval = diff ± t_{1−α/2, df} · se
```

Write `welch(y_c, y_t, alpha=0.05)` returning a dict with `diff`, `se`, `t`, `df`, `p_value`, `ci_low`, `ci_high`. Inputs are array-likes. Raise `ValueError` if an arm has fewer than 2 values.

The tests compare with `scipy.stats.ttest_ind(y_t, y_c, equal_var=False)`, including the degrees of freedom and the confidence interval.

## Example

```text
50 +- 20 (3,000 users) against 51.5 +- 25 (3,200 users):  diff 1.379, se 0.572, t 2.410, df 6043.0, p 0.0160, CI [0.257, 2.501]
```
