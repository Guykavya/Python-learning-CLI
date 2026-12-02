## Hint 1

Build the answer from small pieces: the cost of one call (p014), multiplied by `1 + retry_overhead`; then calls per day and days; then the speed formula. For the peak: how many calls per second on average, and how many times busier is the peak? How long does each call stay in the system?

## Hint 2

```text
cached = int(in_tok * cached_share);  per_call = call_cost(...) * (1 + retry_overhead)
latency = ttft + out_tok / tokens_per_s;  peak_rate = calls_per_day / 86400 * peak_factor;  concurrent = peak_rate * latency
```
