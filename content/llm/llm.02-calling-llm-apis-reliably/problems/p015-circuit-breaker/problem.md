# Circuit breaker

Chapter section 3.4. Retrying is right for a *blip* and wrong for an *outage*: every request would spend its whole deadline failing. A **circuit breaker** per provider fails fast during an outage.

Write `CircuitBreaker(clock, failure_threshold=3, reset_after_s=30.0)`:

- states: `"closed"` (normal), `"open"` (skip the provider), `"half-open"` (let a trial call through);
- the breaker counts `failures` in a row; `record_failure()` adds one, and **opens** the circuit (remembers `opened_at = clock.time()`) when the count reaches the threshold **or** when the failure happens in the half-open state;
- `state` (a property): `"closed"` if the circuit was never opened (or was closed again); otherwise `"half-open"` if at least `reset_after_s` seconds have passed since `opened_at`, else `"open"`;
- `allow()` is `True` unless the state is `"open"`;
- `record_success()` resets the count to 0 and closes the circuit.

`clock` has `time()`; the tests use a virtual clock.

## Example

```text
threshold 3, reset 30 s:  fail, fail -> closed;  fail -> open (allow() is False)
+30 s -> half-open (allow() is True);  fail -> open again (a new 30 s);  ... +30 s, success -> closed
```
