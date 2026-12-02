# The first alert day

Chapter sections 7.2, 7.3 and 9.2. A monitor reads a day of production traffic, compares it with the reference and says `ok`, `DRIFT`,
or `insufficient data`; an **alert rule** turns the daily statuses into one alarm day. `solution.py` already has `psi_numeric`,
`psi_categorical` and the class `Reference` (the training-time deciles, category shares and score distribution; the attributes are
`edges`, `values`, `shares`, `score_edges`, `scores`). Write:

**`drift_report(ref, window, scores, min_rows=300, psi_alert=0.2)`**
- `window` is a DataFrame with the columns `tenure_months`, `monthly_spend`, `support_tickets` (numeric) and `plan`, `region`
  (categorical); `scores` are the model's scores for those rows;
- if `len(window) < min_rows`: return `{"status": "insufficient data", "n": len(window), "alerts": []}`. **A small window is not
  an alert**: on 100 rows even a stable feature reaches a PSI near 0.1 by chance (chapter 7.2);
- otherwise compute `psi[c]` for each numeric column with `psi_numeric(ref.values[c], window[c].to_numpy(), ref.edges[c])` and for each
  categorical column with `psi_categorical(ref.shares[c], window[c].tolist())`;
- `alerts` = the sorted names of the features with `psi[c] > psi_alert`; `status` is `"DRIFT"` if there are alerts, else `"ok"`;
- return `{"status", "n", "psi", "alerts", "score_psi"}` where `score_psi = psi_numeric(ref.scores, scores, ref.score_edges)`.

**`first_alert_day(statuses, consecutive=2)`**: the statuses are one per day, day 1 first. Return the **day number** (1-based) on which
`consecutive` `"DRIFT"` statuses in a row are completed, or `None`. Any other status (`ok` or `insufficient data`) breaks the run.

The test replays 30 days of 500 customers, with a price change (spend +25%, more premium customers) injected from day 15.

## Example

```python
first_alert_day(["ok", "DRIFT", "ok", "DRIFT", "DRIFT", "DRIFT"])        # 5
first_alert_day(["DRIFT", "insufficient data", "DRIFT"])                  # None
```
