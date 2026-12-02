## Hint 1

Which two numbers do you keep for the histogram (count and sum), and which separate structure do you keep for the percentile? Why are
they different (all requests versus the last N)?

## Hint 2

Nearest rank: sort, compute `ceil(q * n / 100)`, subtract 1 to get a Python index. For the histogram: when a latency is recorded, find
the **first** bucket whose bound it does not exceed; when printing, add up the counts so far.

## Hint 3

```text
record(ms): recent.append(ms); count += 1; total += ms; counts[first i with ms <= buckets[i]] += 1
percentile(q): if no values: None; v = sorted(recent); v[max(1, ceil(q * len(v) / 100)) - 1]
metrics_text: header; running total over counts -> one line per bound; +Inf line with count; sum with 3 decimals; count; join with "\n" + "\n"
make_metrics_app: GET /metrics returns recorder.metrics_text() with response_class=PlainTextResponse
```
