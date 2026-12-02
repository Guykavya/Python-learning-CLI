import json
import math
import re

import pytest
from fastapi.testclient import TestClient

from conftest import MINI, OLD, V3, AlertRule, TokenBucket, VirtualClock, make_service
from solution import create_app

Q = "How long do I have to return an unused item?"
OTHER = ["How long is the warranty on tents?", "How much does the Aurora 3 tent weigh?", "How many days does express shipping take?",
         "Who pays customs duties on international orders?", "What do I need to make a warranty claim?"]


def build(cache=True, limiter=None, rules=None, token="s3cret", **cfg):
    pipe, router, backends, clock, metrics, logger = make_service(cache_ttl=3600.0 if cache else None, **cfg)
    client = TestClient(create_app(pipe, router, clock, rate_limiter=limiter, rules=rules, admin_token=token), raise_server_exceptions=False)
    return client, pipe, router, backends, clock, metrics, logger


def ask(client, q=Q, user="ana", **headers):
    return client.post("/ask", json={"question": q, "user_id": user}, headers=headers)


# ---------------------------------------------------------------------------------------------- /ask: the contract
def test_ask_returns_the_whole_contract():
    client, *_ = build()
    r = ask(client)
    body = r.json()
    assert r.status_code == 200 and "30 days" in body["answer"] and body["refused"] is False, f"a normal question is answered from the documents. Got {r.status_code} {r.text[:200]}"
    assert set(body) >= {"request_id", "answer", "refused", "citations", "model", "cache_hit", "latency_ms", "cost_usd", "tokens", "spans_ms"}, (
        f"the body has request_id, answer, refused, citations, model, cache_hit, latency_ms, cost_usd, tokens and spans_ms (the chapter's list). Got {sorted(body)}")
    assert "trace" not in body, "the Trace object is for the service, not for the user: remove it from the body (and turn its spans into spans_ms)."
    assert body["citations"][0]["title"] == "Returns and Refunds Policy" and body["model"] == OLD and body["cache_hit"] is False, "the first citation is the Returns and Refunds Policy, the model is the stable one, and a first request is a cache miss."
    assert set(body["spans_ms"]) >= {"retrieve", "llm"} and body["spans_ms"]["llm"] > 0, "spans_ms maps each span name to its duration in milliseconds."
    assert r.headers["x-request-id"] == body["request_id"], "the request id is in the header and in the body, and is the same."
    assert r.headers["x-cache"] == "miss" and float(r.headers["x-cost-usd"]) == body["cost_usd"] > 0, "X-Cache is 'miss' or 'hit'; X-Cost-USD is the cost of this request in dollars."


def test_an_unanswerable_question_is_a_refusal_not_an_error():
    client, *_ = build()
    r = ask(client, "Do you sell climbing ropes?")
    assert r.status_code == 200 and r.json()["refused"] is True, "'I could not find that' is a valid answer (200), and the body says refused."


@pytest.mark.parametrize("payload", [{"question": "", "user_id": "ana"}, {"question": "x" * 501, "user_id": "ana"}, {"question": "ok?", "user_id": "bad id!"},
                                     {"question": "ok?", "user_id": ""}, {"question": "ok?"}, {"user_id": "ana"}])
def test_input_is_validated_before_any_model_call(payload):
    client, pipe, router, backends, *_ = build()
    r = client.post("/ask", json=payload)
    assert r.status_code == 422, f"invalid input is a 422 (got {r.status_code}): the question has 1 to 500 characters, the user id 1 to 64 characters from [A-Za-z0-9_.@-]."
    assert sum(b.calls for b in backends.values()) == 0, "a rejected request must cost nothing: no model call."
    assert "x-request-id" in r.headers, "even a 422 carries a request id."


def test_a_rejected_request_does_not_use_up_a_rate_limit_token():
    clock = VirtualClock()
    client, *_ = build(limiter=TokenBucket(clock, 1, 1.0))
    for _ in range(3):
        assert client.post("/ask", json={"question": "", "user_id": "ana"}).status_code == 422, "an invalid request must give 422 each time, before the rate limiter."
    assert ask(client).status_code == 200, "validation comes BEFORE the rate limiter: three invalid requests must not have used the only token."


# ---------------------------------------------------------------------------------------------- request ids
def test_a_safe_incoming_request_id_is_kept_and_reaches_the_log():
    client, pipe, router, backends, clock, metrics, logger = build()
    r = ask(client, **{"X-Request-ID": "trace-abc-123"})
    assert r.headers["x-request-id"] == "trace-abc-123" and r.json()["request_id"] == "trace-abc-123", "a safe id (letters, digits, '_' and '-', 1 to 64 characters) is kept."
    assert logger.records()[-1]["request_id"] == "trace-abc-123", "the same id goes to the pipeline, so that the log line of this request carries it."


@pytest.mark.parametrize("evil", ["x y\tz", "a" * 65, "bad!id", "x;Set-Cookie=1"])
def test_an_unsafe_request_id_is_replaced_never_echoed(evil):
    client, *_ = build()
    got = ask(client, **{"X-Request-ID": evil}).headers["x-request-id"]
    assert re.fullmatch(r"[0-9a-f]{12}", got), f"{evil!r} is attacker-controlled text: replace it with uuid.uuid4().hex[:12] (12 hex characters). Got {got!r}"


# ---------------------------------------------------------------------------------------------- caching
def test_a_cache_hit_costs_nothing():
    client, pipe, router, backends, clock, metrics, logger = build()
    first = ask(client)
    second = ask(client, "  how LONG do I have to return an unused item  ")
    a, b = first.json(), second.json()
    assert b["cache_hit"] is True and b["cost_usd"] == 0 and b["tokens"] == {"input": 0, "output": 0} and b["answer"] == a["answer"], "the second request is served from the cache: same answer, cost 0, no tokens."
    assert second.headers["x-cache"] == "hit" and float(second.headers["x-cost-usd"]) == 0.0, "the headers tell the same story: X-Cache hit, X-Cost-USD 0."
    assert b["latency_ms"] < a["latency_ms"] / 50 and backends[OLD].calls == 1, "a hit takes milliseconds and makes no model call."


def test_changing_the_model_never_serves_the_old_answer_and_rollback_restores_it():
    client, pipe, router, *_ = build()
    ask(client)
    router.start_canary(V3, 100)
    assert ask(client).json()["cache_hit"] is False, "a different model version has a different cache key."
    router.rollback()
    assert ask(client).json()["cache_hit"] is True, "back on the old model its entry is valid again."


def test_an_outage_falls_back_and_the_fallback_answer_is_not_cached():
    client, pipe, router, backends, clock, metrics, logger = build()
    backends[OLD].down = True
    r = ask(client)
    assert r.status_code == 200 and r.json()["model"] == MINI, "the primary is down: the cheaper fallback model answers (200, not an error)."
    assert metrics.counter("fallback_total") == 1, "the fallback is recorded in a metric."
    backends[OLD].down = False
    router._reliable[OLD].opened_at = None
    again = ask(client)
    assert again.json()["cache_hit"] is False and again.json()["model"] == OLD and again.headers["x-cache"] == "miss", "the provider is back: the question must be answered by the primary, not from a poisoned cache entry."


# ---------------------------------------------------------------------------------------------- failures
def test_a_total_outage_is_a_clean_503_with_a_request_id():
    client, pipe, router, backends, *_ = build()
    for b in backends.values():
        b.down = True
    r = ask(client)
    body = r.json()
    assert r.status_code == 503, f"every model is down: 503, got {r.status_code}."
    assert body["error"] == "provider_unavailable" and "language model" in body["message"], f"a stable error code and a generic message. Got {body}"
    assert body["request_id"] == r.headers["x-request-id"], "the 503 body carries the request id."
    assert "unavailable (503)" not in r.text and "BackendError" not in r.text and "Traceback" not in r.text, "no provider details, no stack trace in the body."


def test_a_timeout_is_a_504():
    client, pipe, router, backends, *_ = build(llm_timeout_s=0.1)
    for b in backends.values():
        b.slow_factor = 100.0
    r = ask(client)
    assert r.status_code == 504 and r.json()["error"] == "timeout" and r.json()["request_id"] == r.headers["x-request-id"], f"a model that is too slow is a 504 with the code 'timeout' and the request id. Got {r.status_code} {r.text}"


def test_the_service_recovers_after_an_outage():
    client, pipe, router, backends, *_ = build()
    for b in backends.values():
        b.down = True
    assert ask(client).status_code == 503, "when every backend is down the service must answer 503."
    for b in backends.values():
        b.down = False
    router._reliable[OLD].opened_at = None
    router._reliable[OLD].failures = 0
    assert ask(client).status_code == 200, "after the outage, normal service resumes."


# ---------------------------------------------------------------------------------------------- health, metrics, dashboard
def test_liveness_and_readiness():
    client, pipe, router, backends, *_ = build()
    assert client.get("/health/live").status_code == 200 and client.get("/health/live").json() == {"status": "ok"}, "liveness: the process is running."
    ready = client.get("/health/ready")
    assert ready.status_code == 200 and ready.json()["status"] == "ready", "nothing is wrong yet: ready."
    backends[OLD].down = True
    for i in range(3):
        ask(client, OTHER[i], user=f"u{i}")
    assert router._reliable[OLD].breaker_state == "open", "after three failed requests the breaker of the stable model must be open."
    ready = client.get("/health/ready")
    assert ready.status_code == 503 and ready.json()["status"] == "degraded" and ready.json()["breakers"][OLD] == "open", (
        "a breaker is open: NOT ready (503) and the body names the breaker, so a load balancer stops sending traffic.")
    assert client.get("/health/live").status_code == 200, "...but still alive: restarting would not help, the provider is sick."


def test_a_half_open_breaker_is_ready_again():
    client, pipe, router, backends, clock, *_ = build()
    backends[OLD].down = True
    for i in range(3):
        ask(client, OTHER[i], user=f"u{i}")
    clock.sleep(31)
    assert client.get("/health/ready").status_code == 200, "after the cool-down the breaker is half-open: one trial request may go through, so the service is ready."


def test_the_metrics_page_is_prometheus_text():
    client, *_ = build()
    ask(client)
    ask(client)
    r = client.get("/metrics")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain"), "metrics are plain text."
    assert 'requests_total{status="200"} 2' in r.text and "request_latency_seconds_count 2" in r.text and "cost_dollars_total" in r.text, "the page is the pipeline's metrics.render()."


def test_the_dashboard_shows_the_window_and_no_alerts_when_all_is_well():
    client, *_ = build(rules=[AlertRule("slow", "p95_latency_s", ">", 2.0)])
    r = client.get("/dashboard")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html"), "an HTML page, also when nothing has been served yet (an empty window must not crash)."
    ask(client)
    page = client.get("/dashboard").text
    assert "p95_latency_s" in page and "cache_hit_rate" in page and "cost_per_1k" in page, "the table has one row for every window statistic."
    assert "<li>none</li>" in page, "with no alert firing the list says 'none'."


def test_a_slow_provider_fires_the_latency_alert_on_the_dashboard():
    rules = [AlertRule("slow", "p95_latency_s", ">", 2.0), AlertRule("errors", "error_rate", ">", 0.05)]
    client, pipe, router, backends, *_ = build(cache=False, rules=rules)
    for b in backends.values():
        b.slow_factor = 5.0
    for i in range(25):
        assert ask(client, f"What is the warranty on tents? {i}", user=f"u{i}").status_code == 200, "each request must be served with 200: slow answers are still answers, not errors."
    page = client.get("/dashboard").text
    assert "slow: p95_latency_s" in page, f"25 requests at five times the normal latency: the 'slow' alert must be listed on the dashboard. Page: {page[:400]}"
    assert "errors: error_rate" not in page, "no request failed: the 'errors' rule must not fire."


def test_the_dashboard_escapes_html():
    client, *_ = build(rules=[AlertRule("<script>alert(1)</script>", "p95_latency_s", ">", 0.0001, min_requests=1)])
    ask(client)
    page = client.get("/dashboard").text
    assert "<script>" not in page and "&lt;script&gt;" in page, "a rule name (or any text that is not yours) must be HTML-escaped with html.escape before it goes into the page."


# ---------------------------------------------------------------------------------------------- rate limit, admin, privacy
def test_the_rate_limit_returns_429_with_retry_after_then_recovers():
    bucket_clock = VirtualClock()
    client, pipe, router, backends, clock, metrics, logger = build(limiter=TokenBucket(bucket_clock, 2, 1.0))
    assert [ask(client, OTHER[i], user="ana").status_code for i in range(3)] == [200, 200, 429], "a burst of 2, then the third request is refused."
    r = ask(client, OTHER[3], user="ana")
    assert r.status_code == 429 and r.headers["retry-after"] == "1", f"the next token is 1.0 s away: Retry-After '1' (whole seconds, rounded up). Got {r.headers.get('retry-after')!r}"
    assert r.json()["error"] == "rate_limited" and r.json()["retry_after_s"] == 1 and r.json()["request_id"] == r.headers["x-request-id"], "the 429 body: error, retry_after_s and the request id."
    assert ask(client, OTHER[4], user="bob").status_code == 200, "another user has their own bucket."
    assert backends[OLD].calls == 3, "refused requests make no model call (ana 2 + bob 1, all different questions)."
    assert metrics.counter("requests_total", status="429") == 2, "every refused request is counted in requests_total with status 429."
    bucket_clock.sleep(2)
    assert ask(client, OTHER[3], user="ana").status_code == 200, "after waiting, the tokens are back."


def test_without_a_limiter_nothing_is_limited():
    client, *_ = build(limiter=None)
    assert all(ask(client, user="ana").status_code == 200 for _ in range(10)), "without a limiter every request must be served with 200."


def test_a_retry_after_that_is_not_a_whole_second_is_rounded_up():
    bucket_clock = VirtualClock()
    client, *_ = build(limiter=TokenBucket(bucket_clock, 1, 0.4))
    assert ask(client).status_code == 200, "the first request with a full bucket must be served with 200."
    r = ask(client)
    assert r.status_code == 429 and r.headers["retry-after"] == str(math.ceil(1 / 0.4)) == "3", "a wait of 2.5 s is announced as 3 s."


def test_admin_rollback_needs_the_token():
    client, pipe, router, *_ = build(token="s3cret")
    router.start_canary(V3, 50)
    assert client.post("/admin/rollback").status_code == 403, "no token: forbidden."
    assert client.post("/admin/rollback", headers={"X-Admin-Token": "wrong"}).status_code == 403, "a wrong token: forbidden."
    assert router.canary == V3, "a refused call must change nothing."
    r = client.post("/admin/rollback", headers={"X-Admin-Token": "s3cret"})
    assert r.status_code == 200 and r.json() == {"stable": OLD, "canary": None}, "the right token rolls back and reports the state."
    assert router.canary is None and router.percent == 0, "a successful rollback clears the canary and the percentage."


def test_without_a_configured_token_the_admin_route_is_closed():
    client, pipe, router, *_ = build(token=None)
    router.start_canary(V3, 50)
    assert client.post("/admin/rollback", headers={"X-Admin-Token": ""}).status_code == 403, "no admin token configured: the route is closed to everybody (an empty header must not match an empty token)."
    assert router.canary == V3, "with no admin token configured nothing may change: the canary must still be running."


def test_logs_metrics_and_pages_contain_no_personal_data():
    bucket_clock = VirtualClock()
    client, pipe, router, backends, clock, metrics, logger = build(limiter=TokenBucket(bucket_clock, 1, 1.0))
    email = "ana@example.com"
    ask(client, user=email)
    ask(client, user=email)                                               # a 429
    backends[OLD].down = True
    ask(client, "What is the warranty on tents?", user="ben")
    everything = "\n".join(logger.lines) + client.get("/metrics").text + client.get("/dashboard").text
    assert email not in everything and "ana@" not in everything, "the user id is an email address: it must never appear in a log line, a metric label or the dashboard (the pipeline hashes it; do not add it back in the 429 path)."
    first = json.loads(logger.lines[0])
    assert first["event"] == "request" and re.fullmatch(r"[0-9a-f]{8}", first["user"]), "the pipeline's log line holds an 8-character hash of the user, not the id."
