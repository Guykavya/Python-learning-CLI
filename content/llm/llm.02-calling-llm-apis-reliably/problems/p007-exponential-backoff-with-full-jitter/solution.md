## Approach

Exponential growth gives a struggling provider more time after each failure; the cap stops waits from growing absurdly; full jitter spreads clients that failed together. The `Retry-After` floor respects an explicit request from the provider. The `rng` is injected so tests are reproducible.

## Code

```python
def backoff_delay(attempt, policy, rng, retry_after=None):
    if attempt < 1:
        raise ValueError("attempt numbers start at 1")
    ceiling = min(policy.max_delay, policy.base_delay * 2 ** (attempt - 1))
    delay = rng.uniform(0.0, ceiling)
    return max(delay, retry_after) if retry_after is not None else delay
```

## Cost

`O(1)`.

## Another way

"Equal jitter" (half the ceiling plus a random half) keeps a minimum wait; "decorrelated jitter" bases each wait on the previous one. The chapter's simulation: 1,000 clients without jitter put all 1,000 retries into one 0.1-second slot; with full jitter the busiest slot gets 321 and the load spreads over 144 slots.
