import random

import pytest

import solution as S


class Clock:
    """A virtual clock: sleep() moves `now`, nothing really waits."""
    def __init__(self):
        self.now = 0.0

    def time(self):
        return self.now

    def sleep(self, s):
        self.now += max(0.0, s)


def script(*outcomes):
    calls = []

    def send():
        calls.append(1)
        o = outcomes[len(calls) - 1]
        if isinstance(o, Exception):
            raise o
        return o
    return send, calls


def test_recovers_and_waits_on_the_virtual_clock():
    send, calls = script(S.RateLimitError("slow down", 429, 2.0), S.ServerError("overloaded", 503), "hello")
    clock = Clock()
    out = S.call_with_retries(send, S.RetryPolicy(), clock, random.Random(3))
    assert out == "hello" and len(calls) == 3, "The call must succeed on the third try: retry on the rate-limit and server errors, return the successful value."
    r = random.Random(3)
    expected = max(r.uniform(0.0, 0.5), 2.0) + r.uniform(0.0, 1.0)
    assert clock.now == pytest.approx(expected), "wait with clock.sleep(backoff_delay(attempt, policy, rng, err.retry_after)); Retry-After 2.0 is a floor."


def test_permanent_errors_are_raised_at_once():
    for err in (S.AuthError("bad key", 401), S.BadRequestError("bad", 400), S.NotFoundError("no model", 404), S.ContextLengthError("too long", 400)):
        send, calls = script(err, "never")
        clock = Clock()
        with pytest.raises(type(err)):
            S.call_with_retries(send, S.RetryPolicy(), clock, random.Random(0))
        assert len(calls) == 1 and clock.now == 0.0, f"{type(err).__name__} is not retryable: one call, no waiting."


def test_gives_up_after_max_attempts():
    send, calls = script(*[S.ServerError("down", 503)] * 10)
    clock = Clock()
    with pytest.raises(S.RetriesExhausted) as e:
        S.call_with_retries(send, S.RetryPolicy(max_attempts=3), clock, random.Random(0))
    assert len(calls) == 3 and e.value.attempts == 3, "max_attempts counts every try, including the first."
    assert isinstance(e.value.last_error, S.ServerError), "When retries run out, RetriesExhausted must keep the last error that happened as last_error."
    r = random.Random(0)
    assert clock.now == pytest.approx(r.uniform(0, 0.5) + r.uniform(0, 1.0)), "two waits between three attempts, none after the last."


def test_every_retryable_kind_is_retried():
    for err in (S.RequestTimeout("slow"), S.MalformedResponse("html"), S.RateLimitError("429", 429), S.ServerError("529", 529)):
        send, calls = script(err, "ok")
        assert S.call_with_retries(send, S.RetryPolicy(), Clock(), random.Random(0)) == "ok" and len(calls) == 2, f"A retryable error ({type(err).__name__}) must be retried once and then the OK value returned (2 calls in total)."


def test_other_exceptions_pass_through():
    send, calls = script(ZeroDivisionError("a bug in send"), "never")
    with pytest.raises(ZeroDivisionError):
        S.call_with_retries(send, S.RetryPolicy(), Clock(), random.Random(0))
