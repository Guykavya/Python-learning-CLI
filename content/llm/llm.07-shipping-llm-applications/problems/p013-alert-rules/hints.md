## Hint 1

Before you write any code, list for each of the eight numbers **which records** it is computed over: all of them, only the answered ones, or only the answered ones that were not refusals. Which two of the eight have a "population" smaller than the whole window, and what should they return when that population is empty?

## Hint 2

`window_stats`: build `answered = [r for r in records if r.ok]` and `real = [r for r in answered if not r.refused]` once, then compute each key from the right list. `evaluate_alerts`: compute the stats once, then loop over the rules in order; check the direction and the metric name first (a typo must raise), then skip small windows, then compare the value with the threshold using a **strict** `>` or `<`.

## Hint 3

```text
stats = window_stats(records)
for rule in rules:
    if rule.direction not in ("above", "below") or rule.metric not in METRICS: raise ValueError
    if stats["n"] == 0 or stats["n"] < rule.min_requests: continue
    value = stats[rule.metric]
    if (above and value > threshold) or (below and value < threshold):
        fired.append({"name":..., "metric":..., "value": value, "threshold":..., "direction":...})

citation_rate = cited among `real`  (1.0 if real is empty)
refusal_rate  = refused among `answered`  (0.0 if answered is empty)
```
