import pytest
from fastapi.testclient import TestClient

from conftest import VirtualClock
from solution import TokenBucket, create_app


def post(client, user="ana"):
    return client.post("/ask", json={"question": "How long is the warranty?", "user_id": user})


def make(capacity=3, rate=0.5):
    clock = VirtualClock()
    return TestClient(create_app(clock, capacity=capacity, rate=rate)), clock


def test_the_bucket_by_itself_burst_then_wait_times():
    clock = VirtualClock()
    bucket = TokenBucket(clock, capacity=2, rate=1.0)
    assert [bucket.take("ana"), bucket.take("ana")] == [0.0, 0.0], "a new user starts with a full bucket: capacity=2 allows two requests at once."
    assert bucket.take("ana") == pytest.approx(1.0), "level 0, rate 1/s: one token is 1.0 second away."
    clock.sleep(0.5)
    assert bucket.take("ana") == pytest.approx(0.5), "half a second later the level is 0.5: the wait is (1 - 0.5) / 1 = 0.5 s. (The refused request above used no token.)"
    clock.sleep(0.5)
    assert bucket.take("ana") == 0.0, "after a full second a whole token has arrived: allowed."


def test_the_bucket_is_capped_at_capacity_and_users_are_independent():
    clock = VirtualClock()
    bucket = TokenBucket(clock, capacity=2, rate=1.0)
    clock.sleep(3600)
    assert [bucket.take("ana"), bucket.take("ana")] == [0.0, 0.0] and bucket.take("ana") > 0, "an hour of idle time does not buy an hour of burst: the level never goes above capacity."
    assert bucket.take("bob") == 0.0, "bob has his own, full bucket."


def test_the_burst_then_429_with_retry_after_in_whole_seconds():
    client, clock = make(capacity=3, rate=0.5)
    assert [post(client).status_code for _ in range(3)] == [200, 200, 200], "a burst of `capacity` requests is served."
    r = post(client)
    assert r.status_code == 429, "the (capacity + 1)-th request in the burst is refused with 429."
    assert r.headers["retry-after"] == "2", f"level 0 and rate 0.5/s: the next token is 2.0 s away, so Retry-After is '2'. Got {r.headers.get('retry-after')!r}"
    assert r.json() == {"error": "rate_limited", "retry_after_s": 2}, "the body repeats the wait as an integer."


def test_retry_after_is_rounded_up_never_down_and_never_zero():
    client, clock = make(capacity=3, rate=0.5)
    for _ in range(3):
        post(client)
    clock.sleep(0.5)                                       # level 0.25: the next token is (1 - 0.25) / 0.5 = 1.5 s away
    r = post(client)
    assert r.status_code == 429 and r.headers["retry-after"] == "2", "1.5 seconds rounded UP is 2: told to come back after 1 s, the client would be refused again."
    clock.sleep(1.25)                                      # level 0.875: 0.25 s away
    r = post(client)
    assert r.status_code == 429 and r.headers["retry-after"] == "1", "a wait of 0.25 s is sent as 1: the header is never 0."


def test_after_waiting_the_user_is_served_again_and_the_bucket_refills_slowly():
    client, clock = make(capacity=3, rate=0.5)
    for _ in range(3):
        post(client)
    assert post(client).status_code == 429, "the 4th request with a capacity of 3 and no time passing must be refused with 429."
    clock.sleep(2.0)
    assert post(client).status_code == 200, "after the advertised wait the request is served."
    assert post(client).status_code == 429, "that token was the only one that had arrived."


def test_refused_requests_do_not_cost_anything_or_delay_the_refill():
    client, clock = make(capacity=1, rate=1.0)
    assert post(client).status_code == 200, "after 1 s with rate 1.0 one token has arrived and the request must be served."
    for _ in range(5):
        assert post(client).status_code == 429, "while limited, every further request must be refused with 429 and cost nothing."
    clock.sleep(1.0)
    assert post(client).status_code == 200, "hammering the service while limited must not push the next allowed time further away."


def test_another_user_is_not_affected():
    client, clock = make(capacity=2, rate=0.5)
    for _ in range(3):
        post(client, "ana")
    assert post(client, "ana").status_code == 429, "ana used her capacity and the next request must be refused with 429."
    assert post(client, "bob").status_code == 200 and post(client, "bob").status_code == 200, "bob has his own bucket and is served."
    assert post(client, "bob").status_code == 429, "bob has used his two tokens too: his third request must be refused with 429."


def test_the_normal_response_and_validation_are_unchanged():
    client, _ = make()
    r = post(client, "ana")
    assert r.status_code == 200 and r.json() == {"answer": "ok for ana"} and "retry-after" not in r.headers, "a normal request gives 200, the answer body, and no retry-after header."
    assert client.post("/ask", json={"question": "", "user_id": "ana"}).status_code == 422, "validation still happens (a rejected request is not worth a token, but 422 comes first from the framework)."
