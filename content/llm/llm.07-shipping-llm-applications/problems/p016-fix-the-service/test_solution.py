import re

import pytest
from fastapi.testclient import TestClient

from conftest import DOCS, MINI, OLD, SPECS, V2, Config, FakeBackend, ModelRouter, RagSystem, ResponseCache, VirtualClock
from solution import create_app

Q = "How long do I have to return an unused item?"
RAG = RagSystem(DOCS, Config())


def build(**kw):
    clock = VirtualClock()
    backends = {m: FakeBackend(s, clock) for m, s in SPECS.items()}
    router = ModelRouter(backends, OLD, clock, fallback=MINI)
    cache = ResponseCache(clock)
    client = TestClient(create_app(RAG, router, cache, **kw), raise_server_exceptions=False)
    return client, router, backends, cache, clock


def ask(client, q=Q, user="ana", **headers):
    return client.post("/ask", json={"question": q, "user_id": user}, headers=headers)


def test_the_happy_path_works():
    client, _, backends, *_ = build()
    first = ask(client)
    body = first.json()
    assert first.status_code == 200 and "30 days" in body["answer"] and body["model"] == OLD and body["cache_hit"] is False and body["fallback"] is False, (
        "a normal question is answered by the primary model, not from the cache, not by the fallback.")
    assert first.headers["x-request-id"] == body["request_id"], "the request id is in the header and in the body."
    second = ask(client, "  how LONG do I have to return an unused item  ").json()
    assert second["cache_hit"] is True and second["answer"] == body["answer"] and backends[OLD].calls == 1, "the same question again (other spelling) is a cache hit and costs no model call."


def test_validation_and_request_ids_still_work():
    client, _, backends, *_ = build()
    assert client.post("/ask", json={"question": "", "user_id": "ana"}).status_code == 422, "an empty question must be rejected with 422."
    assert sum(b.calls for b in backends.values()) == 0, "validation happens before any model call."
    assert ask(client, **{"X-Request-ID": "trace-abc-123"}).headers["x-request-id"] == "trace-abc-123", "a safe incoming X-Request-ID must be echoed back unchanged in the response header."
    assert re.fullmatch(r"[0-9a-f]{12}", ask(client, **{"X-Request-ID": "bad id!"}).headers["x-request-id"]), "an unsafe incoming id is replaced."


def test_bug_1_a_new_model_never_gets_the_old_models_cached_answer():
    client, router, *_ = build()
    old = ask(client).json()
    assert old["model"] == OLD, "the first request is served by the old (stable) model."
    router.start_canary(V2, 100)                                   # every user is now served by the new model version
    new = ask(client).json()
    assert new["cache_hit"] is False and new["model"] == V2, (
        "BUG 1: after the switch to a new model version the cache returned the old model's answer. The model id is a part of the cache key: "
        "a different model answers differently, so it must have a different key.")
    assert "Based on the documents" in new["answer"], "the new version (v2 behaviour) really answered this request."
    router.rollback()
    again = ask(client).json()
    assert again["cache_hit"] is True and again["model"] == OLD, "back on the old model its own cached answer is valid again (entries of both models live side by side)."


def test_bug_2_a_fallback_answer_is_served_but_never_cached():
    client, router, backends, cache, clock = build()
    backends[OLD].down = True
    during = ask(client).json()
    assert during["model"] == MINI and during["fallback"] is True, "during the outage the cheaper fallback model answers, and the response says so."
    assert len(cache) == 0, "BUG 2: the fallback model's answer was stored in the cache. Do not cache a degraded answer."
    backends[OLD].down = False
    router._reliable[OLD].opened_at = None                         # the operator has seen the provider recover and the breaker closes
    after = ask(client).json()
    assert after["cache_hit"] is False and after["model"] == OLD and after["fallback"] is False, (
        "BUG 2: after the outage the service kept serving the poisoned entry from the cache. Once the provider is back, the question must be answered by the primary again.")
    assert len(cache) == 1, "the healthy answer of the primary IS cached."


def test_bug_3_a_total_outage_is_a_clean_503_with_a_request_id():
    client, router, backends, *_ = build()
    for b in backends.values():
        b.down = True
    r = ask(client)
    body = r.json()
    assert r.status_code == 503, "every provider is down: 503."
    assert body.get("request_id") == r.headers["x-request-id"], "BUG 3: the error body has no request id. A user who reports the problem must be able to give an id that finds the request in the logs."
    assert body["error"] == "provider_unavailable" and "language model" in body["message"], "the body has a stable error code and a generic message for the user."
    assert "unavailable (503)" not in r.text and "(500)" not in r.text and "BackendError" not in r.text, (
        f"BUG 3: the 503 body leaks the provider's own error text ({r.text}). Never show internals to a user; log them instead.")


def test_bug_3_a_timeout_is_a_clean_504_without_provider_text():
    client, router, backends, *_ = build()
    for b in backends.values():
        b.slow_factor = 1000.0                                      # every call exceeds the 5 s timeout of the service
    r = ask(client)
    body = r.json()
    assert r.status_code == 504 and body["error"] == "timeout", "a timeout is a 504 with the error code 'timeout'."
    assert body.get("request_id") == r.headers["x-request-id"] and "did not answer" not in r.text, "same rules as the 503: a request id, and no provider text."


def test_a_failed_request_is_not_cached_and_the_next_one_recovers():
    client, router, backends, cache, clock = build()
    for b in backends.values():
        b.down = True
    assert ask(client).status_code == 503 and len(cache) == 0, "when every backend is down the request fails with 503 and nothing is cached."
    for b in backends.values():
        b.down = False
    router._reliable[OLD].opened_at = None
    router._reliable[OLD].failures = 0
    ok = ask(client)
    assert ok.status_code == 200 and ok.json()["model"] == OLD, "after the outage the service answers normally."


def test_the_prompt_and_index_versions_are_still_part_of_the_key():
    client, router, backends, cache, clock = build(index_version="idx-2")
    ask(client)
    other = TestClient(create_app(RAG, router, cache, index_version="idx-3"))
    assert other.post("/ask", json={"question": Q, "user_id": "ana"}).json()["cache_hit"] is False, "a different index version is a different key: do not remove the parts that were already there."
