class BackendError(Exception):
    """The error every provider failure becomes (same fields as the chapter's)."""

    def __init__(self, message, status=500, retryable=True):
        super().__init__(message)
        self.status, self.retryable = status, retryable


class ReliableBackend:
    def __init__(self, primary, fallback, clock, *, max_attempts=2, base_delay=0.2, failure_threshold=3, reset_after_s=30.0):
        self.primary, self.fallback, self.clock = primary, fallback, clock
        self.max_attempts, self.base_delay = max_attempts, base_delay
        self.threshold, self.reset_after = failure_threshold, reset_after_s
        self.failures, self.opened_at = 0, None
        self.served_by = None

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
                        raise                                   # not a provider error: a bug, do not hide it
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
