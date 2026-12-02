# Alert rules

Chapter sections 4.2 and 4.4. Nobody watches a dashboard all day. An **alert rule** says "tell me when this number crosses that line". Ours are evaluated over a **window** of recent requests, they need a **minimum number of requests** (so five unlucky requests do not page anyone), and they include signals that are specific to LLM services: **cost per thousand requests**, the **citation rate** and the **refusal rate**. The last two matter because a changed model can keep returning HTTP 200 while quietly getting worse.

`starter.py` gives you two dataclasses (`RequestRecord`, `AlertRule`) and the nearest-rank `percentile` you wrote in p009. Write `window_stats(records)` and `evaluate_alerts(records, rules)`.

## `RequestRecord`

| field | meaning |
|---|---|
| `ok` | the request got an answer (False: it failed with a 503 or a 504) |
| `latency_s` | seconds the request took, **failed requests too** |
| `cost` | dollars (0.0 for a failure or a cache hit) |
| `cache_hit` | the answer came from the cache |
| `refused` | the answer was "I could not find that" |
| `cited` | the answer cited a source |

## `window_stats(records)`

Returns a dict with exactly these keys. For an empty list return `{"n": 0}`.

| key | value |
|---|---|
| `n` | number of records |
| `error_rate` | share of records with `ok` False |
| `p50_latency_s`, `p95_latency_s`, `p99_latency_s` | nearest-rank percentiles of `latency_s` over **all** records |
| `cost_per_1k` | `sum(cost) / n * 1000` (dollars per thousand requests, hits and failures included) |
| `cache_hit_rate` | share of records with `cache_hit` |
| `citation_rate` | among the records that are `ok` **and not** `refused`, the share with `cited`; `1.0` if there are none |
| `refusal_rate` | among the `ok` records, the share that are `refused`; `0.0` if there are none |

## `evaluate_alerts(records, rules)`

An `AlertRule` has `name`, `metric` (one of the keys above except `n`), `direction` (`"above"` or `"below"`), `threshold` and `min_requests` (default 20). Go through the rules **in order** and return a list with one dict for each rule that fires:

```python
{"name": rule.name, "metric": rule.metric, "value": the stat, "threshold": rule.threshold, "direction": rule.direction}
```

- A rule is skipped when the window has fewer than `rule.min_requests` records (and always when it is empty).
- `above` fires when `value > threshold`, `below` when `value < threshold`. **Equal does not fire.**
- An unknown `metric` or `direction` raises `ValueError` (a typo in a rule must not silently disable an alert).

## Example

```python
records = [RequestRecord(True, 0.4, 0.001)] * 19 + [RequestRecord(True, 9.0, 0.001)]      # 20 requests, one very slow
stats = window_stats(records)
stats["p95_latency_s"]      # 0.4   rank 19 of 20: the single slow request is the p100, not the p95
stats["p99_latency_s"]      # 9.0   rank 20
evaluate_alerts(records, [AlertRule("slow", "p99_latency_s", "above", 2.0)])
# [{'name': 'slow', 'metric': 'p99_latency_s', 'value': 9.0, 'threshold': 2.0, 'direction': 'above'}]
```
