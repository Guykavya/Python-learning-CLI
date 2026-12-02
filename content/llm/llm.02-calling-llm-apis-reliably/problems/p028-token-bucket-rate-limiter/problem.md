# Token bucket rate limiter

Chapter section 6.1. A **client-side rate limiter** keeps you under the provider's limit, so you rarely meet a 429. A **token bucket** holds up to `capacity` tokens and refills at `rate` tokens per second; a request takes `n` tokens if they are there. Short bursts pass; the long-run rate is limited.

Write `TokenBucket(clock, capacity, rate)`:

- it starts **full** (`capacity` tokens) at `clock.time()`;
- before every operation, **refill**: add `(now − last) × rate`, never above `capacity`, and set `last = now`;
- `try_acquire(n=1.0)`: if at least `n` tokens are available take them and return `True`, else return `False` (and take nothing);
- `wait_time(n=1.0)`: seconds until `n` tokens will be available: `0.0` if they are, else `(n − level) / rate`;
- asking for more than `capacity` can never succeed: both methods raise `ValueError`.

`clock` has `time()`; the tests use a virtual clock.

## Example

```text
capacity 5, rate 2 per second, at t = 0:  7 requests -> True, True, True, True, True, False, False
wait_time() = 0.5 s;  after waiting 0.5 s: try_acquire() -> True
```
