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


def provider(clock, steps):
    """Each step is ('hang',), ('slow', seconds, value) or ('fail', error). Records the timeouts it was given."""
    seen = []

    def send(timeout):
        seen.append(timeout)
        step = steps[min(len(seen) - 1, len(steps) - 1)]
        if step[0] == "hang":
            clock.sleep(timeout)
            raise S.RequestTimeout(f"no answer within {timeout:.1f}s")
        if step[0] == "slow":
            if step[1] >= timeout:
                clock.sleep(timeout)
                raise S.RequestTimeout("too slow")
            clock.sleep(step[1])
            return step[2]
        raise step[1]
    return send, seen


def test_a_hanging_provider_stops_exactly_at_the_deadline():
    clock = Clock()
    send, seen = provider(clock, [("hang",)])
    with pytest.raises(S.DeadlineExceeded):
        S.call_with_deadline(send, S.RetryPolicy(request_timeout_s=10.0, deadline_s=30.0), clock, random.Random(1))
    r = random.Random(1)
    w1, w2 = r.uniform(0, 0.5), r.uniform(0, 1.0)
    assert len(seen) == 3 and seen[:2] == [10.0, 10.0], f"three attempts, the first two with the full timeout: {seen}"
    assert seen[2] == pytest.approx(30.0 - (20.0 + w1 + w2)), "the last attempt is shortened to the time that remains."
    assert clock.now == pytest.approx(30.0) and clock.now <= 30.0 + 1e-9, f"stop at the deadline, never after it (clock at {clock.now:.3f})."


def test_a_wait_that_would_cross_the_deadline_is_not_slept():
    clock = Clock()
    send, seen = provider(clock, [("fail", S.RateLimitError("slow down", 429, 25.0)), ("slow", 1.0, "late")])
    with pytest.raises(S.DeadlineExceeded):
        S.call_with_deadline(send, S.RetryPolicy(deadline_s=20.0), clock, random.Random(0))
    assert clock.now == 0.0 and len(seen) == 1, "Retry-After 25 s does not fit in a 20 s deadline: give up now instead of sleeping first."


def test_success_inside_the_deadline():
    clock = Clock()
    send, seen = provider(clock, [("slow", 12.0, "x"), ("slow", 3.0, "answer")])
    out = S.call_with_deadline(send, S.RetryPolicy(request_timeout_s=10.0, deadline_s=30.0), clock, random.Random(2))
    assert out == "answer" and len(seen) == 2, "The second attempt should succeed: a timed-out first attempt is retried, giving the answer after exactly 2 sends."
    r = random.Random(2)
    assert clock.now == pytest.approx(10.0 + r.uniform(0, 0.5) + 3.0), "a timed-out attempt costs its timeout, then the wait, then the second attempt."


def test_attempt_limit_and_permanent_errors_still_apply():
    clock = Clock()
    send, seen = provider(clock, [("fail", S.ServerError("down", 503))])
    with pytest.raises(S.RetriesExhausted):
        S.call_with_deadline(send, S.RetryPolicy(max_attempts=2, deadline_s=1000.0), clock, random.Random(0))
    assert len(seen) == 2, "max_attempts must also apply when a deadline is set: with max_attempts=2 there must be exactly 2 sends."
    clock = Clock()
    send, seen = provider(clock, [("fail", S.AuthError("bad key", 401))])
    with pytest.raises(S.AuthError):
        S.call_with_deadline(send, S.RetryPolicy(), clock, random.Random(0))
    assert len(seen) == 1, "A permanent error (401) must not be retried: exactly 1 send, and the error is raised."
