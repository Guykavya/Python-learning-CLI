## Approach

A token bucket is "lazy": it never runs a timer. It remembers each user's level and the moment it last looked, and computes the refill when the next request arrives. That makes it `O(1)` per request and exact on a virtual clock.

Two details make it a good citizen. A refused request **stores the refreshed level but takes nothing**: the user does not lose tokens by retrying, so a client that obeys `Retry-After` is served on time. And the header is rounded **up**: `Retry-After` is an integer number of seconds, and a client told "1" when the real wait is 1.5 s would come back too early and be refused again (and the retry storm the header is meant to prevent begins). The `max(1, ...)` keeps the header from ever being `0`, which clients read as "retry now".

## Code

```python
def take(self, user):
    now = self.clock.time()
    level, last = self.levels.get(user, (self.capacity, now))
    level = min(self.capacity, level + (now - last) * self.rate)
    if level >= 1:
        self.levels[user] = (level - 1, now)
        return 0.0
    self.levels[user] = (level, now)
    return (1 - level) / self.rate

# in the route
wait = bucket.take(body.user_id)
if wait > 0:
    seconds = max(1, math.ceil(wait))
    return JSONResponse(status_code=429, content={"error": "rate_limited", "retry_after_s": seconds},
                        headers={"Retry-After": str(seconds)})
```

## Complexity

`O(1)` time per request; memory grows with the number of users seen, so a real service evicts idle buckets (a user whose bucket is full again can be forgotten) or keeps them in Redis with an expiry.

## Another way

A **fixed window** counter ("10 requests per minute", reset on the minute) is simpler but lets a client send 20 requests around the boundary of two windows. A **sliding log** keeps a timestamp per request and is exact but uses memory per request. The token bucket is the usual compromise: a burst allowance plus a steady rate, in two numbers. Behind several server processes the state must be shared (Redis with an atomic script) or each process allows its own share *(general knowledge)*.
