## Approach

Lazy refill makes the bucket a few lines of arithmetic: the elapsed time since the last call tells you how many tokens arrived. The capacity is the allowed burst; the rate is the sustained limit. `wait_time` lets a caller sleep exactly as long as needed instead of polling.

## Code

```python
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
```

## Cost

`O(1)` per call.

## Another way

Use one bucket for requests per minute and another for tokens per minute (providers limit both), acquiring the estimated tokens of a call before sending it. Across several processes the bucket must live in a shared store. A leaky bucket smooths the output to a constant rate instead of allowing bursts.
