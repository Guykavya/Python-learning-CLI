## Approach

The client's job is to turn the messy world (network errors, HTML error pages, JSON error bodies, headers) into **two** clean outcomes: a `Completion`, or one of a few typed errors. Everything above it (retries, fallbacks, the API) then works with types, not with HTTP details.

## Code

```python
"""Given code (chapter section 3.1): error classes, classify_status and the Completion record. Do not change it."""
from dataclasses import dataclass

import httpx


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


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str
    model: str


def complete(transport, messages, *, api_key="test-key", model="fake-small", system=None, max_tokens=512, temperature=0.0, timeout=10.0, base_url="https://api.fake-llm.test"):
    body = {"model": model, "max_tokens": max_tokens, "temperature": temperature, "messages": messages}
    if system:
        body["system"] = system
    http = httpx.Client(transport=transport, base_url=base_url)
    try:
        resp = http.post("/v1/messages", json=body, headers={"x-api-key": api_key}, timeout=timeout)
    except httpx.TimeoutException:
        raise RequestTimeout(f"no answer within {timeout:.1f}s") from None
    except httpx.TransportError as exc:
        raise ServerError(f"connection failed: {exc}") from None
    if resp.is_success:
        try:
            data = resp.json()
            text = "".join(b["text"] for b in data["content"] if b.get("type") == "text")
            return Completion(text, data["usage"]["input_tokens"], data["usage"]["output_tokens"], data["stop_reason"], data["model"])
        except (ValueError, KeyError, TypeError):
            raise MalformedResponse("HTTP 200 but the body is not the expected JSON", resp.status_code) from None
    try:
        message = resp.json()["error"]["message"]
    except (ValueError, KeyError, TypeError):
        message = f"HTTP {resp.status_code}"
    retry_after = resp.headers.get("retry-after")
    raise classify_status(resp.status_code, message, float(retry_after) if retry_after else None)
```

## Cost

One HTTP request.

## Another way

The chapter's `LLMClient` wraps exactly this block in the retry loop of p009 and the deadline of p011, and logs each event. Provider SDKs do the same internally; reading this version makes their exceptions and retry settings easy to understand.
