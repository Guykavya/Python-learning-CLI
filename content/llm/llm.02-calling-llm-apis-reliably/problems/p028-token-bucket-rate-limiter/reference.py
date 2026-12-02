class TokenBucket:
    """`capacity` tokens, refilled at `rate` per second: lets short bursts through, limits the long-run rate."""

    def __init__(self, clock, capacity, rate):
        self.clock, self.capacity, self.rate = clock, capacity, rate
        self.level, self.last = capacity, clock.time()

    def _refill(self):
        now = self.clock.time()
        self.level = min(self.capacity, self.level + (now - self.last) * self.rate)
        self.last = now

    def try_acquire(self, n=1.0):
        if n > self.capacity:
            raise ValueError("a request larger than the capacity can never be served")
        self._refill()
        if self.level >= n:
            self.level -= n
            return True
        return False

    def wait_time(self, n=1.0):
        if n > self.capacity:
            raise ValueError("a request larger than the capacity can never be served")
        self._refill()
        return 0.0 if self.level >= n else (n - self.level) / self.rate
