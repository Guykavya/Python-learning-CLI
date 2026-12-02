import threading
import time

import pytest
from solution import FlightCache

THREADS = 20
JOIN_TIMEOUT = 5.0


class Crowd:
    """Runs `work(i)` in `n` daemon threads released together by a Barrier, and collects what each returned or raised."""

    def __init__(self, n, work):
        self.n, self.work = n, work
        self.results = [None] * n
        self.errors = [None] * n
        self.barrier = threading.Barrier(n)
        self.threads = [threading.Thread(target=self._run, args=(i,), daemon=True) for i in range(n)]

    def _run(self, i):
        try:
            self.barrier.wait(timeout=JOIN_TIMEOUT)
            self.results[i] = self.work(i)
        except BaseException as exc:                      # noqa: BLE001 - the test wants to see every outcome
            self.errors[i] = exc

    def start(self):
        for t in self.threads:
            t.start()

    def finish(self):
        for t in self.threads:
            t.join(timeout=JOIN_TIMEOUT)
        stuck = [t for t in self.threads if t.is_alive()]
        assert not stuck, f"{len(stuck)} of {self.n} threads are still waiting after {JOIN_TIMEOUT} s: a deadlock (is a waiter never woken, or is a lock held while compute() runs?)."


def wait_until(predicate, what, crowd, timeout=JOIN_TIMEOUT):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if predicate():
            return
        if not any(t.is_alive() for t in crowd.threads):
            pytest.fail(f"every thread ended before {what}; errors: {[repr(e) for e in crowd.errors if e][:2]}")
        time.sleep(0.005)
    pytest.fail(f"timed out waiting for {what}")


def test_a_value_is_computed_once_then_served_from_the_cache():
    cache, calls = FlightCache(), []
    assert cache.get("k") is None, "nothing stored yet."
    assert cache.get_or_compute("k", lambda: calls.append(1) or "v") == "v", "get_or_compute must return the computed value."
    assert cache.get_or_compute("k", lambda: calls.append(1) or "other") == "v", "the second call must return the stored value."
    assert len(calls) == 1 and cache.get("k") == "v", "compute() ran once; get() sees the stored value."


def test_twenty_simultaneous_misses_run_compute_once():
    cache, calls, release = FlightCache(), [], threading.Event()

    def compute():
        calls.append(1)
        release.wait(JOIN_TIMEOUT)                       # a slow model call: the other threads arrive while it runs
        return "the answer"

    crowd = Crowd(THREADS, lambda i: cache.get_or_compute("hot question", compute))
    crowd.start()
    wait_until(lambda: len(calls) >= 1, "the leader to start computing", crowd)
    time.sleep(0.2)                                      # every thread has long since reached get_or_compute and is waiting
    release.set()
    crowd.finish()
    assert crowd.errors == [None] * THREADS, f"no thread should fail: {[e for e in crowd.errors if e]}"
    assert len(calls) == 1, f"compute() ran {len(calls)} times for 20 simultaneous requests of the SAME key: only the first miss may compute, the others wait for its result."
    assert crowd.results == ["the answer"] * THREADS, "every waiting thread must get the leader's value."
    assert cache.get("hot question") == "the answer", "the value is stored for later requests."


def test_an_exception_reaches_every_waiter_and_is_not_cached():
    cache, calls, release = FlightCache(), [], threading.Event()

    def failing():
        calls.append(1)
        release.wait(JOIN_TIMEOUT)
        raise RuntimeError("provider unavailable")

    crowd = Crowd(THREADS, lambda i: cache.get_or_compute("k", failing))
    crowd.start()
    wait_until(lambda: len(calls) >= 1, "the leader to start computing", crowd)
    time.sleep(0.2)
    release.set()
    crowd.finish()
    assert all(isinstance(e, RuntimeError) and "provider unavailable" in str(e) for e in crowd.errors), (
        f"every one of the 20 callers must get the RuntimeError of the computation; got {[type(e).__name__ for e in crowd.errors]}. A waiter that gets None or hangs is a bug.")
    assert len(calls) == 1, f"the waiters must share the leader's failure, not call compute() themselves ({len(calls)} calls were made)."
    assert cache.get("k") is None, "a failure must never be stored."
    assert cache.get_or_compute("k", lambda: "recovered") == "recovered", "after a failure the next request computes again (the in-flight record must be removed even when compute raises)."


def test_different_keys_are_computed_in_parallel():
    cache = FlightCache()
    a_started, b_started = threading.Event(), threading.Event()
    seen = {}

    def compute_a():
        a_started.set()
        seen["b_started_while_a_was_running"] = b_started.wait(3.0)
        return "A"

    def compute_b():
        b_started.set()
        return "B"

    results = {}
    ta = threading.Thread(target=lambda: results.setdefault("a", cache.get_or_compute("a", compute_a)), daemon=True)
    tb = threading.Thread(target=lambda: results.setdefault("b", cache.get_or_compute("b", compute_b)), daemon=True)
    ta.start()
    assert a_started.wait(JOIN_TIMEOUT), "the computation of 'a' never started."
    tb.start()
    ta.join(JOIN_TIMEOUT)
    tb.join(JOIN_TIMEOUT)
    assert not ta.is_alive() and not tb.is_alive(), "a thread is stuck."
    assert seen.get("b_started_while_a_was_running") is True, "while 'a' was computing, the computation of 'b' could not start: you hold a lock while compute() runs. Hold it only for the dictionaries."
    assert results == {"a": "A", "b": "B"}, "each key must give its own value: {'a': 'A', 'b': 'B'}."


def test_many_keys_with_many_threads_each_compute_once():
    cache, counts, lock = FlightCache(), {}, threading.Lock()

    def compute_for(key):
        def compute():
            with lock:
                counts[key] = counts.get(key, 0) + 1
            time.sleep(0.02)
            return key.upper()
        return compute

    keys = ["a", "b", "c", "d"]
    crowd = Crowd(THREADS, lambda i: cache.get_or_compute(keys[i % 4], compute_for(keys[i % 4])))
    crowd.start()
    crowd.finish()
    assert crowd.errors == [None] * THREADS, "no thread may raise an error: crowd.errors must be a list of None, one per thread."
    assert crowd.results == [keys[i % 4].upper() for i in range(THREADS)], "each thread gets the value of ITS key."
    assert all(counts[k] == 1 for k in keys), f"each key must be computed exactly once, got {counts}."


def test_a_late_request_after_the_computation_is_a_plain_hit():
    cache, calls = FlightCache(), []
    crowd = Crowd(5, lambda i: cache.get_or_compute("k", lambda: calls.append(1) or "v"))
    crowd.start()
    crowd.finish()
    assert cache.get_or_compute("k", lambda: calls.append(1) or "again") == "v", "a request that arrives later finds the stored value."
    assert len(calls) == 1, "compute() must run exactly once, even for a request that arrives after the value is stored."
