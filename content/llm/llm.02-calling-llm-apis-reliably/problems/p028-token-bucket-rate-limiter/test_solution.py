import pytest

from solution import TokenBucket


class Clock:
    def __init__(self):
        self.now = 0.0

    def time(self):
        return self.now

    def sleep(self, s):
        self.now += max(0.0, s)


def test_the_chapter_burst():
    c = Clock()
    b = TokenBucket(c, capacity=5, rate=2)
    assert [b.try_acquire() for _ in range(7)] == [True] * 5 + [False] * 2, "a full bucket lets a burst of 5 through, then refuses."
    assert b.wait_time() == pytest.approx(0.5), "1 token at 2 per second takes 0.5 s."
    c.sleep(0.5)
    assert b.try_acquire() is True and b.try_acquire() is False, "After 0.5 s at 2 tokens per second exactly one token is back: one request passes, the next is refused."


def test_refill_never_exceeds_the_capacity():
    c = Clock()
    b = TokenBucket(c, capacity=3, rate=1)
    for _ in range(3):
        b.try_acquire()
    c.sleep(100)
    assert [b.try_acquire() for _ in range(4)] == [True, True, True, False], "after a long pause the bucket is full again, but never fuller than its capacity."


def test_fractional_refill_and_larger_requests():
    c = Clock()
    b = TokenBucket(c, capacity=10, rate=4)
    assert b.try_acquire(8) is True, "A request for 8 tokens fits in a full bucket of 10."
    assert b.try_acquire(3) is False, "only 2 tokens are left; a refused request takes nothing."
    assert b.wait_time(3) == pytest.approx(0.25), "(3 - 2) / 4 = 0.25 s."
    c.sleep(0.25)
    assert b.try_acquire(3) is True, "After 0.25 s the bucket has refilled to 3 tokens (fractional refill): the request for 3 must pass."
    assert b.wait_time(1) == pytest.approx(0.25), "With 0 tokens left a request for 1 token must wait 1 / 4 = 0.25 s."


def test_the_long_run_rate_is_limited():
    c = Clock()
    b = TokenBucket(c, capacity=5, rate=2)
    served = 0
    for _ in range(100):                      # one attempt every 0.1 s for 10 s
        served += b.try_acquire()
        c.sleep(0.1)
    assert 24 <= served <= 25, f"5 at once plus 2 per second for about 10 s: about 24 to 25, got {served}."


def test_impossible_requests():
    b = TokenBucket(Clock(), capacity=5, rate=1)
    with pytest.raises(ValueError):
        b.try_acquire(6)
    with pytest.raises(ValueError):
        b.wait_time(6)
