## Hint 1

Which three questions must `complete` answer, in this order? (1) May I call the primary at all right now? (2) If a call fails, is it worth trying the same backend again, and how long do I wait? (3) When I give up on the primary, is there somebody else to call? Write each as an `if`.

## Hint 2

`breaker_state` is a pure function of `opened_at` and the clock: `None` means closed, otherwise compare `clock.time() - opened_at` with `reset_after_s`. In `complete`, wrap the primary call in a `for attempt in range(1, max_attempts + 1)` loop. In the `except`, count the failure, open the breaker when the count reaches the threshold **or when you were half-open**, then `break` if the error is not retryable, if this was the last attempt, or if the breaker is now open. Otherwise `clock.sleep(...)` and loop. Do this loop only when the state is not `open`.

## Hint 3

```text
if breaker_state != "open":
    for attempt in 1..max_attempts:
        try:  result = primary.complete(...)
        except Exception as exc:
            if not hasattr(exc, "retryable"): raise
            was_half_open = breaker_state == "half-open"       # look BEFORE you change opened_at
            failures += 1
            if failures >= threshold or was_half_open: opened_at = clock.time()
            if not exc.retryable or attempt == max_attempts or breaker_state == "open": break
            clock.sleep(base_delay * 2 ** (attempt - 1))
        else:
            failures = 0; opened_at = None; served_by = "primary"; return result
if fallback is None: raise BackendError("no provider available", 503)
served_by = "fallback"; return fallback.complete(...)
```
