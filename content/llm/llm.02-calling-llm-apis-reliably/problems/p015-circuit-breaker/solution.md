## Approach

Computing the state from `opened_at` and the clock (instead of storing it) means the transition open → half-open needs no timer: it happens when someone asks. A failure during the trial re-opens with a fresh cool-down, so a sick provider is probed only once per cool-down.

## Code

```python
class CircuitBreaker:
    """closed -> open after N failures in a row -> half-open after a cool-down -> closed on success, open on failure."""

    def __init__(self, clock, failure_threshold=3, reset_after_s=30.0):
        self.clock, self.threshold, self.reset_after = clock, failure_threshold, reset_after_s
        self.failures, self.opened_at = 0, None

    @property
    def state(self):
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock.time() - self.opened_at >= self.reset_after else "open"

    def allow(self):
        return self.state != "open"

    def record_success(self):
        self.failures, self.opened_at = 0, None

    def record_failure(self):
        self.failures += 1
        if self.failures >= self.threshold or self.state == "half-open":
            self.opened_at = self.clock.time()
```

## Cost

`O(1)` per call.

## Another way

The chapter's `FallbackClient` keeps one breaker per provider: with a threshold of 2 the primary was skipped from the third request on (no extra HTTP calls, the "took" time fell from about 1.5 s to 1.1 s), and after 31 s a trial request found it recovered and closed the circuit. Real breakers often use a failure **rate** over a time window and allow several trial calls.
