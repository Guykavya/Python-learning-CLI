# Latency metrics

Chapter sections 5.2 and 7.1. Service metrics come first: users feel latency before anyone notices drift. Write a `LatencyRecorder`
and a tiny metrics app.

**`LatencyRecorder(maxlen, buckets=(5, 10, 25, 50, 100, 250, 1000))`**
- `record(ms)`: remember one request's latency in milliseconds. Only the **last `maxlen`** values are kept for percentiles
  (`collections.deque(maxlen=...)`). The histogram counters below count **every** request since the start;
- `percentile(q)`: the **nearest-rank** percentile of the kept values, for `0 < q <= 100`. Sort the `n` kept values and return the one
  at 1-based rank `ceil(q * n / 100)`. Return `None` if nothing is recorded;
- `metrics_text()`: the Prometheus-style histogram text of the chapter, as a string ending with a newline:

```text
# TYPE churn_request_latency_ms histogram
churn_request_latency_ms_bucket{le="5"} <count of requests with ms <= 5>
churn_request_latency_ms_bucket{le="10"} <count with ms <= 10>
... one line per bucket, in order; the counts are CUMULATIVE ...
churn_request_latency_ms_bucket{le="+Inf"} <count of all requests>
churn_request_latency_ms_sum <sum of all latencies, 3 decimals>
churn_request_latency_ms_count <count of all requests>
```

**`make_metrics_app(recorder)`**: a FastAPI app with `GET /metrics` that returns `recorder.metrics_text()` as plain text
(`PlainTextResponse`).

## Example

```python
r = LatencyRecorder(maxlen=100, buckets=(5, 10))
for ms in (3, 7, 7, 20):
    r.record(ms)
print(r.metrics_text())
# # TYPE churn_request_latency_ms histogram
# churn_request_latency_ms_bucket{le="5"} 1
# churn_request_latency_ms_bucket{le="10"} 3
# churn_request_latency_ms_bucket{le="+Inf"} 4
# churn_request_latency_ms_sum 37.000
# churn_request_latency_ms_count 4
```
