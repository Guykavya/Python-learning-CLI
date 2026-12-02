## Approach

Two decisions that make a monitor usable. First, **a minimum window size**: PSI on 100 rows is noise (a stable feature reaches about 0.1
by chance, chapter 7.2), so a small window is reported as "insufficient data", which is neither an alert nor a clean bill of health.
Second, **an alert rule over days**: one bad day can be chance or a bad batch, so the alarm needs `consecutive` DRIFT days in a row, and
a day without a verdict breaks the run (we do not know that it was bad). With a threshold of 0.2 and 500-row windows the stable
days stayed under 0.06 in our tests, while the price change gave a PSI of 0.28 to 0.5 on `monthly_spend`.

## Code

```python
def drift_report(ref, window, scores, min_rows=300, psi_alert=0.2):
    if len(window) < min_rows:
        return {"status": "insufficient data", "n": len(window), "alerts": []}
    psi = {c: psi_numeric(ref.values[c], window[c].to_numpy(), ref.edges[c]) for c in NUM}
    psi.update({c: psi_categorical(ref.shares[c], window[c].tolist()) for c in CAT})
    alerts = sorted(c for c, v in psi.items() if v > psi_alert)
    return {"status": "DRIFT" if alerts else "ok", "n": len(window), "psi": psi, "alerts": alerts,
            "score_psi": psi_numeric(ref.scores, np.asarray(scores), ref.score_edges)}


def first_alert_day(statuses, consecutive=2):
    run = 0
    for day, status in enumerate(statuses, 1):
        run = run + 1 if status == "DRIFT" else 0
        if run >= consecutive:
            return day
    return None
```

## Complexity

`O(rows)` per day for the histograms; `O(days)` for the rule.

## Another way

Calibrate the threshold and the window size with **no-drift** windows (chapter 7.2: sample many windows from the reference and look at
the 99th percentile of the PSI), and combine PSI with a KS test as a second opinion on small windows. The alert rule can also be
"two of the last three days" to tolerate one missing day of data.
