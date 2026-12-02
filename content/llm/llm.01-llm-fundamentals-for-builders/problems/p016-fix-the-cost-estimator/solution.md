## The bugs

1. `/ 1e3`: prices are dollars per **million** tokens, so every cost was 1,000 times too large (an estimate that is wrong by a constant factor still looks consistent, which is why such bugs survive).
2. `in_tok * price.input_per_m` bills **all** input at the full rate and the cached tokens again at the cached rate. The fresh part is `in_tok - cached_tok`.
3. `call_latency` returned only the writing time `out_tok / tokens_per_s`; the wait for the first token (`ttft_s`) is part of what the user feels.

## Code

```python
def call_cost(in_tok, out_tok, price, cached_tok=0):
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

Make bugs like these impossible to miss: keep one hand-checked number in a test (the chapter's `$0.00345`), test each formula on its own (so a failing test points to the formula), and test **ratios** (all-cached costs a tenth of full price) that do not depend on the units.
