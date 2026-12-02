# Which failures should you retry?

Chapter sections 1.3 and 3.1. The rule: **retry only if trying the same request again could succeed.** The chapter turns its table into one function, `classify_status`, and a hierarchy of exception classes, each with a `retryable` flag. Hand-trace the program below and write **every line it prints**, in order, in `answer.txt`.

```python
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


def classify_status(status: int, message: str, retry_after: float | None = None) -> LLMError:
    """Turn an HTTP error status into the right exception type."""
    if status == 400 and "too long" in message.lower():
        return ContextLengthError(message, status)
    if status in (400, 413, 422):
        return BadRequestError(message, status)
    if status in (401, 403):
        return AuthError(message, status)
    if status == 404:
        return NotFoundError(message, status)
    if status == 408:
        return RequestTimeout(message, status)
    if status == 429:
        return RateLimitError(message, status, retry_after)
    if status >= 500:
        return ServerError(message, status, retry_after)
    return BadRequestError(message, status)                     # any other 4xx: treat as our fault


cases = [(400, "bad max_tokens"), (400, "prompt is too long: 9000 tokens"), (401, "invalid key"), (403, "forbidden"),
         (404, "model not found"), (413, "request too large"), (429, "slow down"), (500, "oops"), (503, "overloaded"), (529, "overloaded")]
for code, message in cases:
    err = classify_status(code, message)
    print(code, type(err).__name__, "retry" if err.retryable else "fail")
garbage = MalformedResponse("HTTP 200 but the body is not the expected JSON", 200)
print(200, type(garbage).__name__, "retry" if garbage.retryable else "fail")
```

## Example

`classify_status(422, "bad field")` takes the branch `status in (400, 413, 422)` and returns a `BadRequestError`, whose class attribute `retryable` is `False` (inherited from `LLMError`), so the line would be `422 BadRequestError fail`.

## After you answer

Why is a 401 never retried, although retrying it is "harmless"? Why is a 200 response with an HTML error page retried?
