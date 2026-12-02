## Hint 1

A `while True` loop with an attempt counter. In the `except LLMError` branch there are three possible outcomes: raise at once, give up, or wait and loop. In which order must you check them?

## Hint 2

```text
attempt += 1; try: return send()
except LLMError as err:
    if not err.retryable: raise
    if attempt >= policy.max_attempts: raise RetriesExhausted(err, attempt)
    clock.sleep(backoff_delay(attempt, policy, rng, err.retry_after))
```
