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
        self.failures, self.opened_at = 0, None            # consecutive failed attempts; when the breaker opened (None = closed)
        self.served_by = None                              # "primary" or "fallback": who answered the last call

    @property
    def breaker_state(self):
        """'closed', 'open' or 'half-open' (see problem.md)."""
        raise NotImplementedError

    def complete(self, system, user, max_tokens=300, timeout=None):
        """Return a Completion from the primary (with retries) or from the fallback."""
        raise NotImplementedError
