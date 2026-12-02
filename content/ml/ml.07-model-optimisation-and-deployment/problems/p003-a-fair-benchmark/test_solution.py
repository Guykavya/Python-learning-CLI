import pytest

from solution import bench


class FakeClock:
    """Returns scripted start/stop times: call number 2k gives start k, call number 2k+1 gives start k + duration k (seconds)."""

    def __init__(self, durations_ms, gap=0.5):
        self.values = []
        t = 100.0
        for d in durations_ms:
            self.values += [t, t + d / 1000.0]
            t += gap
        self.calls = 0

    def __call__(self):
        v = self.values[self.calls]
        self.calls += 1
        return v


def test_five_timings_sorted_by_hand():
    durations = [5, 1, 4, 2, 3]          # sorted: 1 2 3 4 5 -> mean 3, p50 = sorted[5 // 2] = 3, p95 = sorted[int(5 * 0.95)] = sorted[4] = 5
    clock = FakeClock(durations)
    r = bench(lambda x: None, 0, warmup=0, repeat=5, clock=clock)
    assert r["mean"] == pytest.approx(3.0), "mean = (5+1+4+2+3)/5 = 3.0 ms. Each timing is (stop - start) * 1000, in milliseconds."
    assert r["p50"] == pytest.approx(3.0), "Sort the timings first: [1, 2, 3, 4, 5]; p50 is sorted[len // 2] = 3."
    assert r["p95"] == pytest.approx(5.0), "p95 is sorted[int(len * 0.95)] = sorted[4] = 5 for five timings."


def test_twenty_timings_by_hand():
    durations = [7, 3, 12, 20, 1, 15, 9, 4, 18, 6, 11, 2, 19, 8, 14, 5, 16, 10, 13, 17]     # 1..20 shuffled
    r = bench(lambda x: None, 0, warmup=0, repeat=20, clock=FakeClock(durations))
    assert r["mean"] == pytest.approx(10.5), "mean of 1..20 is 10.5 ms."
    assert r["p50"] == pytest.approx(11.0), "sorted[20 // 2] = sorted[10] = 11 ms."
    assert r["p95"] == pytest.approx(20.0), "sorted[int(20 * 0.95)] = sorted[19] = 20 ms."


def test_warmup_calls_are_made_but_not_timed():
    calls = []
    clock = FakeClock([2, 2, 2])
    bench(lambda x: calls.append(x), "input", warmup=4, repeat=3, clock=clock)
    assert len(calls) == 7, "fn must be called warmup + repeat = 4 + 3 = 7 times."
    assert clock.calls == 6, "The clock is read twice per timed call (6 times), never during warm-up."


def test_the_input_is_passed_to_fn_unchanged():
    seen = []
    bench(lambda x: seen.append(x), [1, 2, 3], warmup=1, repeat=2, clock=FakeClock([1, 1]))
    assert seen == [[1, 2, 3]] * 3, "Call fn(x) with the same x every time."


def test_real_clock_is_the_default_and_gives_positive_numbers():
    r = bench(lambda x: sum(range(1000)), None, warmup=2, repeat=10)
    assert 0 < r["p50"] <= r["p95"], "With the real clock the timings are positive and p50 <= p95."
    assert r["p50"] < 1000, "Milliseconds, not seconds or microseconds: a tiny function does not take a second."
