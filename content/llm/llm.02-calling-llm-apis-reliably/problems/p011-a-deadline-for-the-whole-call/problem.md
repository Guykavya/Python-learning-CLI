# A deadline for the whole call

Chapter section 3.3. A per-attempt timeout is not enough: four attempts of 10 seconds plus the waits keep a user waiting for almost a minute. Add a **deadline for the whole call**, waits included.

Write `call_with_deadline(send, policy, clock, rng)` (the error classes, `RetryPolicy` and `backoff_delay` are given in `starter.py`):

- `started = clock.time()`. Before **each** attempt compute `remaining = policy.deadline_s − (clock.time() − started)`; if `remaining <= 0` raise `DeadlineExceeded`;
- the attempt is `send(timeout)` with `timeout = min(policy.request_timeout_s, remaining)`, so the last attempt is **shortened** to the time that is left (the tests' `send` advances the clock itself and raises `RequestTimeout` when it "hangs");
- on a non-retryable error raise it; when the attempts are used up raise `RetriesExhausted(err, attempt)`;
- otherwise compute `delay = backoff_delay(attempt, policy, rng, err.retry_after)`; if `clock.time() − started + delay >= policy.deadline_s`, raise `DeadlineExceeded` **now** (do not sleep and then fail anyway); else `clock.sleep(delay)` and try again.

The clock must **never** go past the deadline because of your code.

## Example

```text
a provider that hangs; request_timeout 10 s, deadline 30 s, rng Random(1)
attempt 1: timeout 10.0 -> t = 10.0; wait 0.067 | attempt 2: timeout 10.0 -> t = 20.067; wait 0.847
attempt 3: timeout 9.086 (what is left) -> t = 30.0 | the next wait would cross the deadline: DeadlineExceeded
```
