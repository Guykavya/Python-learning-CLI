class CircuitBreaker:
    def __init__(self, clock, failure_threshold=3, reset_after_s=30.0):
        self.clock = clock
        self.failures = 0

    @property
    def state(self):
        return "closed"

    def allow(self):
        return True

    def record_success(self):
        pass

    def record_failure(self):
        self.failures += 1
