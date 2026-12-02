## Approach

Cost, latency and load are three separate quantities that you multiply by different things: cost by traffic and retries, latency by nothing, concurrency by rate and latency. Write them as three lines of arithmetic with every assumption as a parameter; then a sensitivity analysis is just calling the function with one parameter changed.

## Code

```python
def call_cost(in_tok, out_tok, price, cached_tok=0):
    if in_tok < 0 or out_tok < 0 or cached_tok < 0 or cached_tok > in_tok:
        raise ValueError("token counts must be non-negative and cached_tok must not exceed in_tok")
    rate = price.cached_input_per_m if price.cached_input_per_m is not None else price.input_per_m
    return ((in_tok - cached_tok) * price.input_per_m + cached_tok * rate + out_tok * price.output_per_m) / 1e6


def call_latency(out_tok, speed):
    return speed.ttft_s + out_tok / speed.tokens_per_s


def estimate(calls_per_day, in_tok, out_tok, price, speed, *, cached_share=0.0, retry_overhead=0.05, peak_factor=8, days=30):
    if not 0.0 <= cached_share <= 1.0:
        raise ValueError("cached_share must be between 0 and 1")
    cached = int(in_tok * cached_share)
    per_call = call_cost(in_tok, out_tok, price, cached) * (1 + retry_overhead)
    latency = call_latency(out_tok, speed)
    peak_rate = calls_per_day / 86400 * peak_factor
    return {"per_call": per_call, "per_day": per_call * calls_per_day, "per_month": per_call * calls_per_day * days,
            "latency_s": latency, "peak_per_s": peak_rate, "peak_concurrent": peak_rate * latency}
```

## Cost

`O(1)`.

## Another way

The chapter's sensitivity table (medium tier, 2,000 calls/day, $652.05/month): replies twice as long $888.30, five times the traffic $3,260.25, 2,100 of 2,200 input tokens cached $294.84. The assumption that moves the bill most is the one to measure first. At the peak the feature needs about 0.75 calls in flight for the medium tier: that is the number to compare with your provider's rate limit.
