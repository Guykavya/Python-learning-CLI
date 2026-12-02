from solution import CircuitBreaker


class Clock:
    """A virtual clock: sleep() moves `now`, nothing really waits."""
    def __init__(self):
        self.now = 0.0

    def time(self):
        return self.now

    def sleep(self, s):
        self.now += max(0.0, s)


def test_opens_after_the_threshold():
    c = Clock()
    b = CircuitBreaker(c, failure_threshold=3, reset_after_s=30)
    assert b.state == "closed" and b.allow(), "A new breaker must start closed and allow calls."
    b.record_failure()
    b.record_failure()
    assert b.state == "closed" and b.allow(), "two failures are below the threshold of 3."
    b.record_failure()
    assert b.state == "open" and not b.allow(), "the third failure in a row opens the circuit: fail fast."


def test_half_open_after_the_cool_down_and_closed_by_a_success():
    c = Clock()
    b = CircuitBreaker(c, 2, 30)
    b.record_failure()
    b.record_failure()
    c.sleep(29.9)
    assert b.state == "open", "The circuit must still be open 29.9 s after it opened (reset_after_s is 30): compare the elapsed time with the cool-down."
    c.sleep(0.1)
    assert b.state == "half-open" and b.allow(), "after reset_after_s the breaker lets a trial call through."
    b.record_success()
    assert b.state == "closed" and b.failures == 0, "A success in half-open state must close the circuit and reset the failure count to 0."


def test_a_failed_trial_reopens_for_a_new_cool_down():
    c = Clock()
    b = CircuitBreaker(c, 3, 30)
    for _ in range(3):
        b.record_failure()
    c.sleep(31)
    assert b.state == "half-open", "After the 30 s cool-down (31 s passed) the state must be half-open."
    b.record_failure()
    assert b.state == "open", "a failure in the half-open state opens the circuit again at once."
    c.sleep(29)
    assert b.state == "open", "the new cool-down starts at the failed trial (t = 31), not at the first opening."
    c.sleep(1)
    assert b.state == "half-open", "The cool-down restarts at the failed trial: 30 s after it the breaker must be half-open again."


def test_a_success_resets_the_count_of_failures_in_a_row():
    c = Clock()
    b = CircuitBreaker(c, 3, 30)
    b.record_failure()
    b.record_failure()
    b.record_success()
    b.record_failure()
    b.record_failure()
    assert b.state == "closed", "failures must be IN A ROW: a success in between resets the count."
