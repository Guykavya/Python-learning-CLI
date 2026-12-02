## Hint 1

A bucket does not need a timer that adds a token every so often. If you remember how many tokens the user had **the last time you looked** and **when** that was, how can you work out how many they have **now**? What must you do so the level never grows beyond the capacity?

## Hint 2

Per user keep `(level, last_look)`. On every `take`: `level = min(capacity, level + (now - last_look) * rate)`. If `level >= 1`, store `(level - 1, now)` and return `0.0`. Otherwise store `(level, now)` (you looked, but you took nothing) and return how long until the level reaches 1: `(1 - level) / rate`. In the route, turn a positive wait into `math.ceil(wait)` seconds, at least 1.

## Hint 3

```text
take(user):
    now = clock.time()
    level, last = levels.get(user, (capacity, now))        # a new user starts full
    level = min(capacity, level + (now - last) * rate)
    if level >= 1:  levels[user] = (level - 1, now); return 0.0
    levels[user] = (level, now); return (1 - level) / rate

route:  wait = bucket.take(user_id)
        if wait > 0: seconds = max(1, ceil(wait)); return JSONResponse(429, {...}, headers={"Retry-After": str(seconds)})
```
