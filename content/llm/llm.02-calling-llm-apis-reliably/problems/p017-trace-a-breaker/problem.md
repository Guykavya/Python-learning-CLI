# Trace a breaker

Chapter section 3.4. Hand-trace the chapter's `CircuitBreaker` (threshold 3, cool-down 30 s) through twelve events and write **every line it prints**, in order, in `answer.txt`.

```python
class CircuitBreaker:
    """closed (normal) -> open after N failures in a row (fail fast, skip the provider) -> half-open after a
    cool-down (let ONE trial call through) -> closed again on success, open again on failure."""

    def __init__(self, clock, failure_threshold: int = 3, reset_after_s: float = 30.0):
        self.clock, self.threshold, self.reset_after = clock, failure_threshold, reset_after_s
        self.failures, self.opened_at = 0, None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock.time() - self.opened_at >= self.reset_after else "open"

    def allow(self) -> bool:
        return self.state != "open"

    def record_success(self) -> None:
        self.failures, self.opened_at = 0, None

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold or self.state == "half-open":
            self.opened_at = self.clock.time()


class Clock:
    def __init__(self):
        self.now = 0.0
    def time(self):
        return self.now
    def sleep(self, s):
        self.now += s

clock = Clock()
b = CircuitBreaker(clock, failure_threshold=3, reset_after_s=30.0)
for event in ["fail", "fail", "fail", "ask", 31, "ask", "fail", 10, "ask", 25, "success", "ask"]:
    if event == "fail":
        b.record_failure()
        label = "fail"
    elif event == "success":
        b.record_success()
        label = "success"
    elif event == "ask":
        label = "ask: " + ("allowed" if b.allow() else "refused")
    else:
        clock.sleep(event)
        label = f"wait {event} s"
    print(f"t={clock.now:>4.0f} {label:<13} state={b.state} failures={b.failures}")
```

## Example

After the first event the clock is still at 0, one failure is counted, and 1 is below the threshold, so the first line is `t=   0 fail          state=closed failures=1`.

## After you answer

Between `t = 31` and `t = 61` the circuit is open again. Why does the new cool-down start at 31 and not at 0?
