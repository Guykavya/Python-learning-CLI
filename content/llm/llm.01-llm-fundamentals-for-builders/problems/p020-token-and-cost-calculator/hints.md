## Hint 1

Build it in slices and test each one before the next: token estimation, the two dataclasses, `call_cost` and `call_latency`, `estimate`, `compare` and `verdict`, then `load_models`, and last `main`. Which of these slices are pure functions you can check with a pencil? Which one touches files and why do the tests use `tmp_path`?

## Hint 2

```text
estimate: cached = int(input * cached_share); per_call = call_cost(...) * (1 + retry_overhead); latency; peak_rate = calls_per_day / 86400 * peak_factor
compare: sorted(estimates, key = per_month);  verdict: collect reasons, ok = no reasons
main: parse arguments; load spec and models; print WARNING if illustrative; print the table; summary line; return 0 or 1
```
