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
