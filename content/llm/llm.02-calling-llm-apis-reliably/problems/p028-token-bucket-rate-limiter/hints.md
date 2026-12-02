## Hint 1

You do not need a timer: store the level and the time of the last update, and catch up on the refill whenever someone asks. What is the level after `t` seconds, and what limits it?

## Hint 2

```text
refill: now = clock.time(); level = min(capacity, level + (now - last) * rate); last = now
try_acquire(n): refill; if level >= n: level -= n; return True; return False
wait_time(n): refill; 0 if level >= n else (n - level) / rate
```
