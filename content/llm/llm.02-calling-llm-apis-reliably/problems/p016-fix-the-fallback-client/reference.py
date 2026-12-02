"""Given code: the chapter's error classes and CircuitBreaker (sections 3.1 and 3.4). Do not change them.
The FallbackClient below it is the code to fix."""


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


class CircuitBreaker:
    """closed (normal) -> open after N failures in a row (fail fast, skip the provider) -> half-open after a
    cool-down (let ONE trial call through) -> closed again on success, open again on failure."""

    def __init__(self, clock, failure_threshold: int = 3, reset_after_s: float = 30.0):
        self.clock, self.threshold, self.reset_after = clock, failure_threshold, reset_after_s
        self.failures, self.opened_at = 0, None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock.time() - self.opened_at >= self.reset_after else "open"

    def allow(self) -> bool:
        return self.state != "open"

    def record_success(self) -> None:
        self.failures, self.opened_at = 0, None

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold or self.state == "half-open":
            self.opened_at = self.clock.time()


class FallbackClient:
    """Try providers in order. `providers` is a list of (name, client). Each has a circuit breaker."""

    def __init__(self, providers, clock, failure_threshold=3, reset_after_s=30.0):
        self.providers = providers
        self.breakers = {name: CircuitBreaker(clock, failure_threshold, reset_after_s) for name, _ in providers}
        self.log = []

    def complete(self, messages, **kwargs):
        errors = []
        for name, client in self.providers:
            breaker = self.breakers[name]
            if not breaker.allow():
                self.log.append((name, "skipped: circuit open"))
                errors.append((name, ServerError("circuit open, provider skipped")))
                continue
            try:
                result = client.complete(messages, **kwargs)
            except (RetriesExhausted, DeadlineExceeded, ContextLengthError) as err:
                if not isinstance(err, ContextLengthError):
                    breaker.record_failure()
                self.log.append((name, f"failed: {type(err).__name__}"))
                errors.append((name, err))
                continue
            breaker.record_success()
            self.log.append((name, "ok"))
            return result
        raise AllProvidersFailed(errors)
