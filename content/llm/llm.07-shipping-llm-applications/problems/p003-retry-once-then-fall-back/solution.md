## Approach

Think of `complete` as three stages. **Gate:** if the breaker is open, skip the primary. **Try:** call the primary up to `max_attempts` times, sleeping a doubling amount of *virtual* time between attempts, and leave the loop early on a non-retryable error or when the breaker opens. **Rescue:** call the fallback, or raise a clean error if there is none.

The breaker state is not stored, it is **derived**: `opened_at` plus the clock say whether the breaker is closed, open or half-open. That removes a whole class of bugs where a stored flag and the time disagree. The one subtle line is the half-open case: a failed trial must reopen the breaker with a fresh `opened_at`, otherwise the primary would be hit on every call after the first cool-down.

## Code

```python
@property
def breaker_state(self):
    if self.opened_at is None:
        return "closed"
    return "half-open" if self.clock.time() - self.opened_at >= self.reset_after else "open"

def complete(self, system, user, max_tokens=300, timeout=None):
    if self.breaker_state != "open":
        for attempt in range(1, self.max_attempts + 1):
            try:
                result = self.primary.complete(system, user, max_tokens, timeout)
            except Exception as exc:
                if not hasattr(exc, "retryable"):
                    raise
                was_half_open = self.breaker_state == "half-open"
                self.failures += 1
                if self.failures >= self.threshold or was_half_open:
                    self.opened_at = self.clock.time()
                if not exc.retryable or attempt == self.max_attempts or self.breaker_state == "open":
                    break
                self.clock.sleep(self.base_delay * 2 ** (attempt - 1))
            else:
                self.failures, self.opened_at = 0, None
                self.served_by = "primary"
                return result
    if self.fallback is None:
        raise BackendError("no provider available", 503)
    self.served_by = "fallback"
    return self.fallback.complete(system, user, max_tokens, timeout)
```

## Complexity

At most `max_attempts + 1` backend calls per request and `O(1)` bookkeeping. The cost is in **time**: with the defaults a request that finds the primary down waits 0.05 + 0.2 + 0.05 s before the fallback even starts; once the breaker is open that waiting disappears (the point of a breaker).

## Another way

The chapter's version adds **jitter** (a random wait between 0 and the backoff) so that thousands of clients do not retry in the same instant; a test then needs a seeded `random.Random`. A thread-safe version would guard `failures` and `opened_at` with a lock, and a production breaker usually counts failures in a time window instead of "in a row". A library such as `tenacity` or `pybreaker` does all of this; writing it once is how you learn what to configure.
