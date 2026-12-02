class TokenBucket:
    def __init__(self, clock, capacity, rate):
        self.clock, self.capacity, self.rate = clock, capacity, rate

    def try_acquire(self, n=1.0):
        return True

    def wait_time(self, n=1.0):
        return 0.0
