import httpx
import pytest

import solution as S
from conftest import FakeProvider, VirtualClock, garbage, ok, slow, status

HI = [{"role": "user", "content": "What is a token?"}]


def test_a_normal_answer():
    p = FakeProvider([ok("A token is a small piece of text.")])
    c = S.complete(p.transport(), HI, system="Be brief.", max_tokens=50)
    assert c == S.Completion("A token is a small piece of text.", 11, 9, "end_turn", "fake-small"), f"got {c}"
    assert p.requests[0]["system"] == "Be brief." and p.requests[0]["max_tokens"] == 50 and "temperature" in p.requests[0], "The request body must carry the system prompt and max_tokens you passed, and a temperature field."


def test_a_cut_off_answer_reports_its_stop_reason():
    c = S.complete(FakeProvider([ok("x" * 400)]).transport(), HI, max_tokens=10)
    assert c.stop_reason == "max_tokens" and c.output_tokens == 10, "A cut-off reply must report stop_reason max_tokens and the output token count from the response."


def test_error_statuses_become_typed_exceptions():
    with pytest.raises(S.RateLimitError) as e:
        S.complete(FakeProvider([status(429, "slow down", retry_after=2.5)]).transport(), HI)
    assert e.value.retry_after == 2.5 and e.value.message == "slow down", "read the message from the error body and Retry-After from the header, as a float."
    with pytest.raises(S.ServerError):
        S.complete(FakeProvider([status(503, "overloaded")]).transport(), HI)


def test_our_own_mistakes_are_not_server_errors():
    p = FakeProvider([ok("x")])
    with pytest.raises(S.AuthError):
        S.complete(p.transport(), HI, api_key="wrong")
    with pytest.raises(S.NotFoundError):
        S.complete(p.transport(), HI, model="fake-huge")
    with pytest.raises(S.ContextLengthError):
        S.complete(p.transport(), [{"role": "user", "content": "x" * 40_000}])
    assert p.requests == [], "the fake rejected all three before scripting a reply."


def test_a_200_with_garbage_is_malformed():
    with pytest.raises(S.MalformedResponse):
        S.complete(FakeProvider([garbage()]).transport(), HI)


def test_a_slow_provider_times_out_on_the_virtual_clock():
    clock = VirtualClock()
    with pytest.raises(S.RequestTimeout):
        S.complete(FakeProvider([slow(20.0)], clock).transport(), HI, timeout=5.0)
    assert clock.now == pytest.approx(5.0), "pass timeout=... to httpx so the fake can honour it."


def test_a_broken_connection_is_a_server_error():
    def broken(request):
        raise httpx.ConnectError("connection refused", request=request)
    with pytest.raises(S.ServerError):
        S.complete(httpx.MockTransport(broken), HI)
