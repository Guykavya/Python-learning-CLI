# Sample ratio mismatch

Chapter section 6.2. If you planned a 50/50 split and 100,000 users arrived, you expect about 50,000 in each arm. A **sample ratio mismatch (SRM)** means the observed counts differ from the planned ratio by more than chance allows. It is the most valuable diagnostic in experimentation: it reveals that assignment or logging is **broken**, and then every metric is suspect, because the arms no longer contain comparable users.

Write `srm_check(n_control, n_treatment, planned_treatment_share=0.5)` returning `(chi2, p_value)` of the chi-square goodness-of-fit test of the observed counts against the planned ratio: expected counts `total · (1 − share)` and `total · share`, `chi2 = Σ (observed − expected)² / expected`, one degree of freedom (use `scipy.stats.chisquare`). Raise `ValueError` if a count is negative, the total is 0, or the share is not strictly between 0 and 1.

Because an SRM signals a bug, not a result, teams use a **strict** threshold: `p < 0.001` means "stop, do not read any metric".

## Example (chapter)

```text
50,215 vs 49,785  -> chi2 1.85,  p 0.17     ok
50,500 vs 49,500  -> chi2 10.00, p 0.0016   borderline: look at the logs
51,000 vs 49,000  -> chi2 40.00, p 2.5e-10  SRM!
```
