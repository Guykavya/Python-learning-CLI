# Exponential backoff with full jitter

Chapter section 3.2. After a transient failure, wait before retrying, and wait **longer** after each failure: up to `base_delay · 2^(attempt−1)`, never more than `max_delay`. Use **full jitter**: a random wait between 0 and that ceiling, so clients that failed together do not retry together.

Write `backoff_delay(attempt, policy, rng, retry_after=None)`:

- `attempt` is the number of the attempt that just failed (1, 2, 3, …); `attempt < 1` raises `ValueError`;
- `policy` has `base_delay` and `max_delay` (seconds);
- `ceiling = min(max_delay, base_delay * 2 ** (attempt − 1))`; the delay is **exactly one** draw `rng.uniform(0.0, ceiling)`;
- a `Retry-After` value from the provider is a **floor**: return `max(delay, retry_after)` when it is given.

## Example

```text
base 0.5, max 8:  ceilings 0.5, 1, 2, 4, 8, 8, 8 ...  for attempts 1, 2, 3, 4, 5, 6, 7
attempt 1 with retry_after=2.0 -> at least 2.0 (the provider asked us to wait)
```
