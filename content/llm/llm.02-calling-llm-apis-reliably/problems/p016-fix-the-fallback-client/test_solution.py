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


class Stub:
    """A client whose complete() follows a script: an exception to raise or a value to return (the last item repeats)."""
    def __init__(self, *outcomes):
        self.outcomes, self.calls = list(outcomes), 0

    def complete(self, messages, **kwargs):
        self.calls += 1
        o = self.outcomes[min(self.calls - 1, len(self.outcomes) - 1)]
        if isinstance(o, Exception):
            raise o
        return o


def down():
    return S.RetriesExhausted(S.ServerError("overloaded", 503), 2)


MSG = [{"role": "user", "content": "hi"}]


def test_falls_back_on_provider_trouble():
    p, b = Stub(down()), Stub("from the backup")
    fb = S.FallbackClient([("primary", p), ("backup", b)], Clock())
    assert fb.complete(MSG) == "from the backup" and fb.log == [("primary", "failed: RetriesExhausted"), ("backup", "ok")], "On provider trouble, fall back to the next provider and log (name, \"failed: <ErrorClass>\") then (name, \"ok\")."


def test_bug_our_own_mistakes_must_not_fall_back():
    for err in (S.AuthError("invalid x-api-key", 401), S.BadRequestError("max_tokens must be positive", 400), S.NotFoundError("no such model", 404)):
        p, b = Stub(err), Stub("from the backup")
        fb = S.FallbackClient([("primary", p), ("backup", b)], Clock())
        with pytest.raises(type(err)):
            fb.complete(MSG)
        assert b.calls == 0, f"{type(err).__name__} is OUR mistake: the next provider would reject the same request, and falling back hides the bug. Catch only RetriesExhausted, DeadlineExceeded and ContextLengthError."


def test_bug_an_open_breaker_skips_the_provider():
    clock = Clock()
    p, b = Stub(down()), Stub("from the backup")
    fb = S.FallbackClient([("primary", p), ("backup", b)], clock, failure_threshold=2, reset_after_s=30)
    for _ in range(4):
        assert fb.complete(MSG) == "from the backup", f"Request {_ + 1} must still be answered by the backup, also when the primary is skipped."
    assert p.calls == 2, f"after 2 failures the primary's circuit is open: requests 3 and 4 must skip it (it was called {p.calls} times). Check breaker.allow() before calling."
    assert ("primary", "skipped: circuit open") in fb.log, "A skipped provider must be logged as (name, \"skipped: circuit open\")."
    clock.sleep(31)
    p.outcomes = ["the primary is back"]
    assert fb.complete(MSG) == "the primary is back" and fb.breakers["primary"].state == "closed", "after the cool-down one trial goes through."


def test_bug_all_the_errors_are_reported():
    p, b = Stub(down()), Stub(S.DeadlineExceeded("deadline of 30s used up"))
    fb = S.FallbackClient([("primary", p), ("backup", b)], Clock())
    with pytest.raises(S.AllProvidersFailed) as e:
        fb.complete(MSG)
    assert [n for n, _ in e.value.errors] == ["primary", "backup"], f"AllProvidersFailed must carry the errors of EVERY provider, in order, not only the last one: got {[n for n, _ in e.value.errors]}."


def test_a_context_error_falls_back_without_hurting_the_breaker():
    p, b = Stub(S.ContextLengthError("prompt is too long", 400)), Stub("the large model fits it")
    fb = S.FallbackClient([("small", p), ("large", b)], Clock(), failure_threshold=1)
    assert fb.complete(MSG) == "the large model fits it", "A context-length error means this provider cannot take the input: move on to the next provider."
    assert fb.breakers["small"].state == "closed", "the small provider is healthy; its window was too small for this input."
