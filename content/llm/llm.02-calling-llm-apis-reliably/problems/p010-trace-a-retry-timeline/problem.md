# Trace a retry timeline

Chapter section 3.3. This problem is the module's `trace` assessment. The program below is a small version of the client's retry loop. **Jitter is disabled** (the `Ceiling` stand-in always returns the top of the range), so every wait is the backoff ceiling, raised to `Retry-After` when the provider sends one. Every attempt takes 0.25 virtual seconds. Hand-trace the three runs and write **every line it prints**, in order, in `answer.txt`.

```python
class LLMError(Exception):
    retryable = False
    def __init__(self, message, retry_after=None):
        super().__init__(message)
        self.message, self.retry_after = message, retry_after

class AuthError(LLMError):
    pass

class RateLimitError(LLMError):
    retryable = True

class ServerError(LLMError):
    retryable = True

class RetriesExhausted(LLMError):
    def __init__(self, last, attempts):
        super().__init__(f"gave up after {attempts} attempts: {last.message}")

class Clock:
    def __init__(self):
        self.now = 0.0
    def sleep(self, s):
        self.now += s

class Ceiling:                              # jitter disabled: always the ceiling
    def uniform(self, a, b):
        return b

def backoff(attempt, retry_after=None, base=0.5, cap=8.0, rng=Ceiling()):
    delay = rng.uniform(0.0, min(cap, base * 2 ** (attempt - 1)))
    return max(delay, retry_after) if retry_after is not None else delay

def run(outcomes, max_attempts=4):
    clock = Clock()
    attempt = 0
    while True:
        attempt += 1
        clock.sleep(0.25)                   # the attempt itself takes 0.25 s
        outcome = outcomes.pop(0)
        if not isinstance(outcome, LLMError):
            print(f"  attempt {attempt}: ok {outcome!r} at t={clock.now:.2f}")
            return
        print(f"  attempt {attempt}: {type(outcome).__name__} at t={clock.now:.2f}")
        if not outcome.retryable:
            print("  stop: not retryable")
            return
        if attempt >= max_attempts:
            print(f"  stop: {RetriesExhausted(outcome, attempt).message}")
            return
        wait = backoff(attempt, outcome.retry_after)
        clock.sleep(wait)
        print(f"  wait {wait:.2f} s")

print("run 1")
run([RateLimitError("slow down", retry_after=2.0), ServerError("overloaded"), ServerError("overloaded"), "hi"])
print("run 2")
run([AuthError("invalid key"), "never reached"])
print("run 3")
run([ServerError("down")] * 3, max_attempts=3)
```

## Example

In run 1, attempt 1 fails at `t = 0.25` with a `RateLimitError`; the ceiling for attempt 1 is `0.5`, but `Retry-After` is `2.0`, so the wait is `max(0.5, 2.0) = 2.00`.

## After you answer

How long did run 1 take in total, and how much of it was waiting? Why does run 2 stop after one attempt even though `max_attempts` is 4?
