import pytest

from conftest import MINI, OLD, SPECS, BackendError, FakeBackend, VirtualClock
from solution import ReliableBackend

SYSTEM = "Answer only from the sources. Cite like [1]."
USER = ('<source n="1" title="Returns and Refunds Policy">\nYou may return unused items in their original packaging within 30 days of delivery.\n</source>\n\n'
        "Question: How long do I have to return an unused item?")


def make(fallback=True, **kw):
    clock = VirtualClock()
    primary = FakeBackend(SPECS[OLD], clock)
    fb = FakeBackend(SPECS[MINI], clock) if fallback else None
    return ReliableBackend(primary, fb, clock, **kw), primary, fb, clock


def one_call_time():
    """The virtual time a healthy call takes on each model, measured on a spare clock."""
    spare = VirtualClock()
    return (FakeBackend(SPECS[OLD], spare).complete(SYSTEM, USER).latency_s, FakeBackend(SPECS[MINI], spare).complete(SYSTEM, USER).latency_s)


PRIMARY_S, FALLBACK_S = one_call_time()


class Rejecting:
    """A primary that always answers 400 Bad Request: an error that is NOT worth retrying."""

    def __init__(self):
        self.calls = 0

    def complete(self, system, user, max_tokens=300, timeout=None):
        self.calls += 1
        raise BackendError("bad request (400)", 400, retryable=False)


def test_a_healthy_primary_answers_without_waiting():
    rb, primary, fb, clock = make()
    out = rb.complete(SYSTEM, USER)
    assert out.model_id == OLD and rb.served_by == "primary", "a healthy primary serves the call, and served_by says 'primary'."
    assert clock.time() == pytest.approx(PRIMARY_S) and primary.calls == 1 and fb.calls == 0, "one call to the primary, no extra waiting, the fallback untouched."
    assert rb.breaker_state == "closed", "no failures: the breaker is closed."


def test_one_transient_failure_is_retried_after_the_base_delay():
    rb, primary, fb, clock = make()
    primary.fail_next = 1
    out = rb.complete(SYSTEM, USER)
    assert out.model_id == OLD and rb.served_by == "primary" and fb.calls == 0, "a retryable error is retried on the primary before anyone thinks about the fallback."
    assert primary.calls == 2, "two attempts on the primary: the failed one and the retry."
    assert clock.time() == pytest.approx(0.05 + 0.2 + PRIMARY_S), (
        "time = the failed attempt (0.05 s in the fake) + the wait base_delay (0.2 s, virtual: use clock.sleep, never time.sleep) + the successful call.")
    assert rb.failures == 0 and rb.breaker_state == "closed", "a success resets the failure count to 0."


def test_two_failures_fall_back_and_mark_the_answer():
    rb, primary, fb, clock = make()
    primary.fail_next = 2
    out = rb.complete(SYSTEM, USER)
    assert out.model_id == MINI and rb.served_by == "fallback", "after max_attempts failures the fallback answers, and served_by says so."
    assert primary.calls == 2 and fb.calls == 1, "two attempts on the primary (the default max_attempts), then one call to the fallback."
    assert clock.time() == pytest.approx(0.05 + 0.2 + 0.05 + FALLBACK_S), "wait between attempts, but NOT after the last failed attempt: the user is already waiting."


def test_the_wait_doubles_with_every_retry():
    rb, primary, fb, clock = make(max_attempts=3, base_delay=0.2)
    primary.fail_next = 2
    out = rb.complete(SYSTEM, USER)
    assert out.model_id == OLD and primary.calls == 3, "with max_attempts=3 the third attempt is the one that succeeds."
    assert clock.time() == pytest.approx(0.05 + 0.2 + 0.05 + 0.4 + PRIMARY_S), "the waits are base_delay x 2^(attempt-1): 0.2 s, then 0.4 s (no randomness)."


def test_a_non_retryable_error_is_never_retried():
    clock = VirtualClock()
    primary, fb = Rejecting(), FakeBackend(SPECS[MINI], clock)
    rb = ReliableBackend(primary, fb, clock)
    out = rb.complete(SYSTEM, USER)
    assert primary.calls == 1, "a 400 will fail again, so retrying only wastes time and money: exactly one attempt."
    assert out.model_id == MINI and rb.served_by == "fallback", "a non-retryable error still falls back."
    assert clock.time() == pytest.approx(FALLBACK_S), "no waiting before the fallback when nothing is retried."


def test_without_a_fallback_the_error_is_clean():
    rb, primary, _, clock = make(fallback=False)
    primary.down = True
    with pytest.raises(Exception) as err:
        rb.complete(SYSTEM, USER)
    assert type(err.value).__name__ == "BackendError" and err.value.status == 503, "no fallback: raise BackendError('no provider available', 503) (the class given in the starter)."
    assert "no provider available" in str(err.value), "keep the chapter's message; do not leak the provider's own error text."


def test_the_breaker_opens_after_three_failed_attempts_and_requests_skip_the_primary():
    rb, primary, fb, clock = make(failure_threshold=3)
    primary.down = True
    rb.complete(SYSTEM, USER)
    assert rb.breaker_state == "closed" and rb.failures == 2, "request 1: two failed attempts, below the threshold of 3, so the breaker is still closed."
    rb.complete(SYSTEM, USER)
    assert primary.calls == 3 and rb.breaker_state == "open", "request 2: its first attempt is the third failure: the breaker opens and the second attempt is NOT made (state open means stop)."
    before, t0 = primary.calls, clock.time()
    out = rb.complete(SYSTEM, USER)
    assert primary.calls == before, "while the breaker is open the primary is not called at all (fail fast)."
    assert out.model_id == MINI and rb.served_by == "fallback" and clock.time() - t0 == pytest.approx(FALLBACK_S), "straight to the fallback: no failed attempts, no waits."


def test_after_the_cool_down_one_trial_closes_the_breaker():
    rb, primary, fb, clock = make()
    primary.down = True
    rb.complete(SYSTEM, USER)
    rb.complete(SYSTEM, USER)
    clock.sleep(29.0)
    assert rb.breaker_state == "open", "29 s after opening, with reset_after_s=30, the breaker is still open."
    clock.sleep(1.0)
    assert rb.breaker_state == "half-open", "30 s after opening it is half-open: one trial call is allowed."
    primary.down = False
    before = primary.calls
    out = rb.complete(SYSTEM, USER)
    assert primary.calls == before + 1 and out.model_id == OLD and rb.served_by == "primary", "the trial goes to the primary and, being healthy, serves the call."
    assert rb.breaker_state == "closed" and rb.failures == 0, "a successful trial closes the breaker and resets the count."


def test_a_failed_trial_reopens_the_breaker_with_one_call_only():
    rb, primary, fb, clock = make()
    primary.down = True
    rb.complete(SYSTEM, USER)
    rb.complete(SYSTEM, USER)
    clock.sleep(30.0)
    before = primary.calls
    out = rb.complete(SYSTEM, USER)
    assert primary.calls == before + 1, "a half-open breaker allows ONE trial call, not max_attempts of them."
    assert rb.breaker_state == "open" and out.model_id == MINI, "the trial failed: the breaker is open again and the fallback serves."
    clock.sleep(29.0)
    assert rb.breaker_state == "open", "the cool-down restarts from the failed trial, not from the first opening."
    clock.sleep(1.0)
    assert rb.breaker_state == "half-open", "after the full cool-down from the failed trial the breaker must be half-open again."


def test_failures_must_be_consecutive_to_open_the_breaker():
    rb, primary, fb, clock = make(failure_threshold=3)
    for _ in range(6):
        primary.fail_next = 1
        rb.complete(SYSTEM, USER)
    assert rb.breaker_state == "closed" and rb.failures == 0, "every call fails once and then succeeds: a success resets the count, so six failures in total never open the breaker."
    assert fb.calls == 0, "the fallback must not be called when the primary recovers on the retry within every call."


def test_a_timeout_is_retried_like_any_retryable_error():
    rb, primary, fb, clock = make()
    primary.slow_factor = 100.0
    out = rb.complete(SYSTEM, USER, timeout=1.0)
    assert primary.calls == 2 and out.model_id == MINI, "BackendTimeout is a retryable error: two attempts, then the fallback."
    assert clock.time() == pytest.approx(1.0 + 0.2 + 1.0 + FALLBACK_S), "each timed-out attempt costs the whole timeout, and the arguments reach the backend."


def test_arguments_are_passed_through_to_the_backend():
    class Spy:
        def __init__(self):
            self.seen = None

        def complete(self, system, user, max_tokens=300, timeout=None):
            self.seen = (system, user, max_tokens, timeout)
            return "ok"

    clock = VirtualClock()
    spy = Spy()
    assert ReliableBackend(spy, None, clock).complete("S", "U", 77, 2.5) == "ok", "return the backend's Completion unchanged."
    assert spy.seen == ("S", "U", 77, 2.5), "pass system, user, max_tokens and timeout through to the backend."


def test_a_bug_that_is_not_a_provider_error_is_not_hidden():
    class Broken:
        def complete(self, *args, **kwargs):
            raise KeyError("my own bug")

    rb = ReliableBackend(Broken(), FakeBackend(SPECS[MINI], VirtualClock()), VirtualClock())
    with pytest.raises(KeyError):
        rb.complete(SYSTEM, USER)
