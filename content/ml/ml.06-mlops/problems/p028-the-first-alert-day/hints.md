## Hint 1

Which numbers does `drift_report` need to compute for every feature, and which helper from the file does it for a numeric feature
and for a categorical one? What must it do **before** computing anything, for a small window?

## Hint 2

For `first_alert_day`, keep a counter of consecutive `DRIFT` days. What happens to the counter on any other status? On which day do
you return?

## Hint 3

```text
drift_report: if len(window) < min_rows: return {"status": "insufficient data", "n": len(window), "alerts": []}
  psi[c] = psi_numeric(ref.values[c], window[c].to_numpy(), ref.edges[c])   for NUM
  psi[c] = psi_categorical(ref.shares[c], window[c].tolist())                for CAT
  alerts = sorted(c for c if psi[c] > psi_alert);  status DRIFT if alerts else ok;  score_psi = psi_numeric(ref.scores, scores, ref.score_edges)
first_alert_day: run = 0; for day, status (day from 1): run = run + 1 if status == "DRIFT" else 0; if run >= consecutive: return day;  end: None
```
