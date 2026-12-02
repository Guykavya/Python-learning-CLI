# The monitored RAG service

Chapter section 8 (the project). This problem is the module's `build` assessment. In the chapter you built a pipeline (cache, retrieval, model, validation, metrics, logs, trace) and then a thin FastAPI service around it. The thin service is the part that the operator and the users actually touch, so this is the part you now write: **the HTTP layer of the monitored RAG service**. The tests mirror the chapter's section 8.2 with new scenarios: a cache hit costs nothing, an outage falls back and is not cached, a total outage is a clean 503 with a request id, a timeout is a 504, a slow provider fires the latency alert, and the logs contain no personal data.

`starter.py` has the imports, `AskRequest` and the window statistics (`window_stats`, `evaluate_alerts`: the chapter's `observability.py`, already written). Write `create_app(pipeline, router, clock, rate_limiter=None, rules=None, admin_token=None)`. It returns a `FastAPI` app. `clock` is the service clock (the pipeline reads it; your routes need no time of their own).

## The objects you are given

The tests build these from the chapter (a fake backend, the pipeline, the router, four small documents) and pass them in. You use only their interface:

```python
pipeline.ask(user_id, question, request_id) -> dict      # request_id, answer, refused, citations, model, cache_hit, latency_ms, cost_usd, tokens, trace
                                                         # raises an error with .status (503, 504), .code ("provider_unavailable", "timeout") and a safe message
pipeline.metrics.render() -> str                         # the Prometheus text;  pipeline.metrics.inc(name, amount=1.0, **labels)
pipeline.records                                         # the list of RequestRecord of every request so far (the window)
dict["trace"].spans                                      # each span has .name and .duration (seconds)
router._reliable                                         # {model_id: object with .breaker_state in ("closed", "open", "half-open")}
router.rollback(); router.stable; router.canary          # the chapter's model router
rate_limiter.take(user_id) -> float                      # 0.0 if allowed, else the seconds to wait (the token bucket of p017); may be None
rules                                                    # a list of alert rules, or None; pass it to evaluate_alerts
```

## The routes

| route | behaviour |
|---|---|
| every response | an `X-Request-ID` header: the incoming one if it matches `[\w-]{1,64}` completely, otherwise a new `uuid.uuid4().hex[:12]` (a header is attacker-controlled text: never echo it blindly). Use a middleware so that 422, 429 and 503 responses have it too |
| `POST /ask` | body `{"question": 1..500 characters, "user_id": 1..64 characters matching ^[\w.@-]+$}`. **Invalid input is a 422 before any model call and before the rate limiter** (a rejected request must not use a token). Then, if `rate_limiter` is not `None` and `take` returns a wait above 0: **429**, header `Retry-After` = the wait rounded **up** to whole seconds (at least 1), body `{"error": "rate_limited", "retry_after_s": n, "request_id": id}`, and count it with `pipeline.metrics.inc("requests_total", status="429")`. Otherwise call `pipeline.ask(user_id, question, request_id)`. On success answer 200 with the pipeline's dict **without** `trace` and with `"spans_ms": {span name: duration in ms rounded to 1 decimal}`, plus the headers `X-Cost-USD` (the cost in dollars as text) and `X-Cache` (`hit` or `miss`). If the pipeline raises its service error, answer with **its status** and the body `{"error": exc.code, "message": str(exc), "request_id": id}`; any other exception is a bug and must not be hidden |
| `GET /health/live` | always `200 {"status": "ok"}`: the process is running |
| `GET /health/ready` | `200 {"status": "ready", "breakers": {model_id: state}}`, but **`503 {"status": "degraded", "breakers": ...}` while any breaker is `open`** (a half-open breaker is ready: one trial request may pass). The load balancer stops sending traffic to a degraded instance; restarting it would not help |
| `GET /metrics` | `text/plain`: `pipeline.metrics.render()` |
| `GET /dashboard` | HTML for an operator: a table with one row per window statistic of the **last 200 records** (`window_stats`), then `<h2>Alerts</h2>` and a list with one `<li>` per fired alert (`evaluate_alerts(window, rules)`), or `<li>none</li>`. **Every piece of text that is not a literal of yours goes through `html.escape`** (a rule name is configuration, but the habit is the point). An empty window (`{"n": 0}`) must not crash |
| `POST /admin/rollback` | header `X-Admin-Token`. If `admin_token` is not set (None or empty) or the header differs: **403**, nothing changes. Otherwise `router.rollback()` and answer `{"stable": router.stable, "canary": router.canary}` |

## Example

```python
client = TestClient(create_app(pipeline, router, clock, rate_limiter=bucket, rules=[AlertRule("slow", "p95_latency_s", ">", 2.0)], admin_token="s3cret"))
r = client.post("/ask", json={"question": "How long do I have to return an unused item?", "user_id": "ana"})
r.status_code, r.headers["x-cache"], r.json()["model"]       # (200, 'miss', 'kestrel-chat@2025-01-15')
client.post("/ask", json={"question": "how LONG do I have to return an unused item", "user_id": "ana"}).headers["x-cache"]     # 'hit', cost 0
client.get("/health/ready").json()["status"]                  # 'ready'
```
