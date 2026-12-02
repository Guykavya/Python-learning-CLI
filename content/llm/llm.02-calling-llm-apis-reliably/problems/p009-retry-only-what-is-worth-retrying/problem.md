# Retry only what is worth retrying

Chapter sections 1.3 and 3.3. `starter.py` gives you the chapter's error classes (each with a `retryable` flag), `RetryPolicy` and `backoff_delay`. Write the retry loop:

`call_with_retries(send, policy, clock, rng)`:

- `send()` makes one attempt: it returns the result or raises one of the error classes;
- return the result of the first attempt that succeeds;
- an error with `retryable == False` (400, 401, 404, 413, …) is **raised at once**: retrying cannot help and would hide a bug;
- a retryable error (429, 5xx, timeout, malformed response) is retried, **unless** that was attempt number `policy.max_attempts`: then raise `RetriesExhausted(last_error, attempts)`;
- between attempts wait `backoff_delay(attempt, policy, rng, err.retry_after)` seconds by calling **`clock.sleep(...)`** (never `time.sleep`: the tests use a virtual clock and read `clock.now`);
- any other exception (not an `LLMError`) is not yours to handle.

## Example

```text
send: RateLimitError(retry_after=2.0), ServerError, "hello"     policy max_attempts 4
-> returns "hello" after 3 attempts; waited max(jitter, 2.0) and then a jittered wait below 1.0
```
