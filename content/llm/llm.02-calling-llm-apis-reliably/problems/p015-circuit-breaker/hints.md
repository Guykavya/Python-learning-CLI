## Hint 1

Store only two things: the number of failures in a row and the time the circuit opened (or `None`). The state can then be **computed** from those and the clock, so it changes by itself when time passes.

## Hint 2

```text
state: None -> "closed";  now - opened_at >= reset -> "half-open";  else "open"
record_failure: failures += 1; if failures >= threshold or state == "half-open": opened_at = now
record_success: failures = 0; opened_at = None
```
