import pytest

import solution as E


@pytest.mark.parametrize("code,cls,retryable", [
    (400, "BadRequestError", False), (401, "AuthError", False), (403, "AuthError", False), (404, "NotFoundError", False),
    (408, "RequestTimeout", True), (413, "BadRequestError", False), (422, "BadRequestError", False), (429, "RateLimitError", True),
    (500, "ServerError", True), (502, "ServerError", True), (503, "ServerError", True), (529, "ServerError", True), (418, "BadRequestError", False)])
def test_each_status_gets_its_class(code, cls, retryable):
    err = E.classify_status(code, "msg")
    assert type(err).__name__ == cls, f"HTTP {code} must become {cls}, got {type(err).__name__}."
    assert err.retryable is retryable and err.status == code and err.message == "msg", f"HTTP {code} must give retryable={retryable}, keep the status code and keep the message text."


def test_a_too_long_400_is_a_context_error():
    err = E.classify_status(400, "Prompt is TOO LONG: 9000 tokens > 8000")
    assert isinstance(err, E.ContextLengthError), "a 400 about the length needs its own type (a bigger model may help); compare case-insensitively."
    assert isinstance(err, E.BadRequestError), "ContextLengthError is still a bad request (not retryable)."
    assert type(E.classify_status(413, "too long")) is E.BadRequestError, "only a 400 is checked for 'too long'."


def test_retry_after_is_carried_for_429_and_5xx():
    assert E.classify_status(429, "slow down", 2.0).retry_after == 2.0, "the wait the provider asked for must reach the retry loop."
    assert E.classify_status(503, "busy", 5.0).retry_after == 5.0, "A 503 must carry the Retry-After value too, not only a 429."
    assert E.classify_status(429, "slow down").retry_after is None, "When no Retry-After is given, retry_after must be None (not 0)."


def test_it_returns_instead_of_raising():
    err = E.classify_status(500, "oops")
    assert isinstance(err, E.LLMError) and isinstance(err, Exception), "return the exception object; the caller decides when to raise it."
