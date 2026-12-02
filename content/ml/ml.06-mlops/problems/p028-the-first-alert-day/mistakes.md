- **Computing PSI on a window of 120 rows** and alerting: the chapter shows that a stable feature gives a PSI near 0.1 on 100 rows.
- **`>=` against `<`**: the rule is `psi > psi_alert`, strictly greater.
- **Counting `insufficient data` as `DRIFT`** (or as `ok` in the middle of a run): it breaks the run; the day is unknown.
- **`enumerate(statuses)` without `1`**: the day is off by one.
- **Returning the day on which the run **started** instead of the day it was completed: the alarm cannot fire before you have seen
  `consecutive` bad days.
- **Using the window's own quantiles for the edges**: the reference defines the bins (`ref.edges`).
- **Alerting on the score PSI too**: the statement's rule uses the features only; the score PSI is reported, not used.
