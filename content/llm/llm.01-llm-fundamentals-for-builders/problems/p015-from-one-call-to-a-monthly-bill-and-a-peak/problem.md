# From one call to a monthly bill and a peak

Chapter section 5.2. One call is cheap; a feature is a call times traffic. You also need the **peak** load, not just the average, and the number of calls in flight at the peak (**Little's law**: average number in the system = arrival rate × time each spends in it).

Write `estimate(calls_per_day, in_tok, out_tok, price, speed, *, cached_share=0.0, retry_overhead=0.05, peak_factor=8, days=30)` returning a dict, and the helpers it needs (`call_cost` of problem p014 and `call_latency`):

- `price` has `input_per_m`, `output_per_m`, `cached_input_per_m` (dollars per **million** tokens, as in p014); `speed` has `ttft_s` (seconds to the first token) and `tokens_per_s`;
- `cached = int(in_tok * cached_share)` input tokens are served from the cache (`cached_share` outside `0..1` raises `ValueError`);
- `per_call = call_cost(in_tok, out_tok, price, cached) * (1 + retry_overhead)` (retries and failures cost money too);
- `latency_s = ttft_s + out_tok / tokens_per_s` (seconds for one call);
- `avg_rate = calls_per_day / 86400` (calls per second); `peak_per_s = avg_rate * peak_factor`;
- keys of the result: `per_call`, `per_day = per_call * calls_per_day`, `per_month = per_day * days`, `latency_s`, `peak_per_s`, `peak_concurrent = peak_per_s * latency_s`.

**The prices and speeds in the tests are illustrative placeholders, not any provider's real values.**

## Example

```text
small tier: input $1.0, output $5.0 per million; ttft 0.3 s, 120 tokens/s
2000 calls/day, 2200 input tokens, 250 output tokens, retry 5%, peak factor 8
per_call 0.0036225, per_month 217.35, latency 2.383 s, peak 0.185 calls/s, 0.44 calls in flight at the peak
```
