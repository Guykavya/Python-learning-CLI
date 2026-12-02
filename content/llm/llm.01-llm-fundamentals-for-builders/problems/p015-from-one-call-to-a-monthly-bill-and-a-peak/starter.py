def call_cost(in_tok, out_tok, price, cached_tok=0):
    return 0.0


def call_latency(out_tok, speed):
    return 0.0


def estimate(calls_per_day, in_tok, out_tok, price, speed, *, cached_share=0.0, retry_overhead=0.05, peak_factor=8, days=30):
    return {"per_call": 0.0, "per_day": 0.0, "per_month": 0.0, "latency_s": 0.0, "peak_per_s": 0.0, "peak_concurrent": 0.0}
