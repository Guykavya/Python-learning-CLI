## Approach

Two budgets: the per-attempt timeout bounds one request; the deadline bounds what the **user** experiences. Shortening the last attempt and refusing a wait that cannot pay off make the deadline exact: the call ends at the deadline at the latest, with a clear `DeadlineExceeded`, instead of overrunning it.

## Code

```python
"""Given code (chapter section 3): error classes, RetryPolicy and backoff_delay. Do not change it."""
from dataclasses import dataclass


class LLMError(Exception):
    """Base class. `retryable` says whether trying the same request again can help."""
    retryable = False

    def __init__(self, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.message, self.status, self.retry_after = message, status, retry_after


class BadRequestError(LLMError):          # 400, 422: our request is wrong; the same request will fail again
    pass


class ContextLengthError(BadRequestError):  # 400 "prompt is too long": a model with a bigger window might work
    pass


class AuthError(LLMError):                # 401, 403: wrong key or no permission
    pass


class NotFoundError(LLMError):            # 404: usually a wrong model name
    pass


class RateLimitError(LLMError):           # 429: too many requests; wait and retry
    retryable = True


class ServerError(LLMError):              # 500, 502, 503, 529 and dropped connections: the provider's problem
    retryable = True


class RequestTimeout(LLMError):           # we gave up waiting
    retryable = True


class MalformedResponse(LLMError):        # HTTP 200 but the body is not what the API promises
    retryable = True


class StreamInterrupted(LLMError):        # a stream broke after some text had arrived
    retryable = False

    def __init__(self, message: str, partial_text: str = ""):
        super().__init__(message)
        self.partial_text = partial_text


class RetriesExhausted(LLMError):         # we tried the allowed number of times
    def __init__(self, last_error: LLMError, attempts: int):
        super().__init__(f"gave up after {attempts} attempts: {last_error.message}", last_error.status)
        self.last_error, self.attempts = last_error, attempts


class DeadlineExceeded(LLMError):         # the whole call (all retries together) ran out of time
    pass


class BudgetExceeded(LLMError):           # our own token budget, not the provider's
    pass


class AllProvidersFailed(LLMError):
    def __init__(self, errors: list):
        super().__init__("every provider failed: " + "; ".join(f"{n}: {e.message}" for n, e in errors))
        self.errors = errors

@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 4            # total tries, including the first
    base_delay: float = 0.5          # seconds; the first retry waits up to this
    max_delay: float = 8.0           # the cap on any single wait
    request_timeout_s: float = 10.0  # how long ONE attempt may wait for the provider
    deadline_s: float = 30.0         # how long the WHOLE call (all attempts and waits) may take


def backoff_delay(attempt, policy, rng, retry_after=None):
    ceiling = min(policy.max_delay, policy.base_delay * 2 ** (attempt - 1))
    delay = rng.uniform(0.0, ceiling)
    return max(delay, retry_after) if retry_after is not None else delay


def call_with_deadline(send, policy, clock, rng):
    started = clock.time()
    attempt = 0
    while True:
        attempt += 1
        remaining = policy.deadline_s - (clock.time() - started)
        if remaining <= 0:
            raise DeadlineExceeded(f"deadline of {policy.deadline_s}s used up")
        timeout = min(policy.request_timeout_s, remaining)
        try:
            return send(timeout)
        except LLMError as err:
            if not err.retryable:
                raise
            if attempt >= policy.max_attempts:
                raise RetriesExhausted(err, attempt) from err
            delay = backoff_delay(attempt, policy, rng, err.retry_after)
            if clock.time() - started + delay >= policy.deadline_s:
                raise DeadlineExceeded(f"deadline of {policy.deadline_s}s would be exceeded by waiting {delay:.1f}s more") from err
            clock.sleep(delay)
```

## Cost

At most `max_attempts` calls; total time at most `deadline_s`.

## Another way

The chapter's client does the same inside `LLMClient.complete` and logs each event; its hanging-provider example ends at exactly 30.00 s with the third attempt shortened to 9.1 s. A timed-out call may still be processed (and billed) by the provider; retries of calls with side effects need idempotency keys (later modules).
