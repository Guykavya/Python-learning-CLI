## Approach

Two small ideas. First, **each statistic has its own population**. Latency, cost and errors describe all requests (a failed request still took time). The citation rate is only meaningful for answers that tried to answer, so refusals and failures are left out of it; the refusal rate is judged among answered requests. When a population is empty the honest value is the one that fires nothing (1.0 citations, 0.0 refusals): during a total outage you want the *error-rate* alert, not a flood of "nobody cites" alerts.

Second, an alert is a **comparison plus guards**. The guard "not enough requests" stops one slow request in a quiet minute from paging someone; the strict comparison means a value exactly on the line does not fire; and a typo in a rule raises, because an alert that silently never fires is worse than no alert (you believe you are protected).

## Code

```python
def window_stats(records):
    n = len(records)
    if n == 0:
        return {"n": 0}
    answered = [r for r in records if r.ok]
    real = [r for r in answered if not r.refused]
    latencies = [r.latency_s for r in records]
    return {
        "n": n,
        "error_rate": (n - len(answered)) / n,
        "p50_latency_s": percentile(latencies, 50),
        "p95_latency_s": percentile(latencies, 95),
        "p99_latency_s": percentile(latencies, 99),
        "cost_per_1k": sum(r.cost for r in records) / n * 1000,
        "cache_hit_rate": sum(r.cache_hit for r in records) / n,
        "citation_rate": sum(r.cited for r in real) / len(real) if real else 1.0,
        "refusal_rate": sum(r.refused for r in answered) / len(answered) if answered else 0.0,
    }
```

`evaluate_alerts` is the loop of hint 3.

## Complexity

`O(n log n)` per evaluation (the percentile sorts three times; sort once if you care). Evaluate over a **sliding window** of the last few hundred requests or the last few minutes, not over all history, or an old incident would keep an alert firing for days.

## Another way

Real systems evaluate rules on the metrics store (Prometheus alert rules in PromQL, evaluated every minute with a `for: 5m` clause so that a spike must last before it pages). Two refinements are worth knowing: alert on a **burn rate** of an error budget rather than on a raw rate, and attach to each alert the **runbook** step to take (chapter section 7.4).
