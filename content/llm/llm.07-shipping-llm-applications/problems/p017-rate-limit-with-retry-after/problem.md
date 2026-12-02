# Rate limit with Retry-After

Chapter section 5.1. One noisy client must not be able to exhaust your budget or the provider's rate limit. The service protects itself with a **per-user rate limit**, a **token bucket**: every user has a bucket that holds up to `capacity` tokens and is refilled continuously at `rate` tokens per second. A request costs one token. A user who has used the whole burst gets **`429 Too Many Requests`**, and a well-behaved client needs to know **when to come back**: the standard header **`Retry-After`** carries that wait in whole seconds.

`starter.py` has the skeleton of a FastAPI service, `create_app(clock, capacity=3, rate=1.0)`, with one route `POST /ask` that answers `{"answer": "ok for <user_id>"}`. Write the `TokenBucket` and wire it into the route.

## `TokenBucket(clock, capacity, rate)`

`take(user)` returns a float:

- **`0.0`** when the request is allowed: one token is used up;
- otherwise **the number of seconds to wait** until one whole token is available, `(1 - level) / rate`, and **no token is used** (a refused request costs nothing and does not delay the refill).

Rules: a user the bucket has never seen starts **full** (`capacity` tokens). Before every decision the level is refilled by `elapsed * rate` seconds since this user's last look, but never above `capacity`. Each user has their own bucket. Time comes from `clock.time()`, never from the real clock; tests move a virtual clock with `clock.sleep(seconds)`:

```python
class VirtualClock:
    def time(self): ...            # virtual seconds
    def sleep(self, seconds): ...  # advances the virtual time
```

## The route

`POST /ask` takes `{"question": str, "user_id": str}` (already declared in the starter). If `take(user_id)` returns a wait above 0, respond with status **429**, the header `Retry-After` set to the wait **rounded up to whole seconds** (`math.ceil`, at least `1`), and the JSON body `{"error": "rate_limited", "retry_after_s": <that same integer>}`. Otherwise answer as before.

## Example

```python
client = TestClient(create_app(clock, capacity=3, rate=0.5))     # a burst of 3, then one request every 2 seconds
[client.post("/ask", json={"question": "hi", "user_id": "ana"}).status_code for _ in range(4)]    # [200, 200, 200, 429]
r = client.post("/ask", json={"question": "hi", "user_id": "ana"})
r.headers["retry-after"]                                          # "2": the next token is 2.0 seconds away
clock.sleep(2)
client.post("/ask", json={"question": "hi", "user_id": "ana"}).status_code     # 200
```
