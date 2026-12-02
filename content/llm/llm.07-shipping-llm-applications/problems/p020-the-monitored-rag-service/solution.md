## Approach

The service is deliberately **thin**: validation, request ids, rate limiting, error mapping, and a handful of operator pages. The work (cache, retrieval, model call, metrics, logs, trace) lives in the pipeline, and the order of operations in `/ask` is the design:

1. **Validate first.** A rejected request costs microseconds; an accepted one may cost a model call. Letting pydantic do it means FastAPI answers 422 before the function body runs, and so before the rate limiter: a malformed request must not use a token.
2. **Rate limit next**, before the expensive part, with `Retry-After` rounded up so that a well-behaved client comes back at the right moment (p017).
3. **Then the pipeline**, with the request id, so that every log line of this request carries it.
4. **Map errors, never leak them.** The pipeline already turns provider failures into a service error with a safe message and a code; the route turns it into a response with the request id in the body. Any other exception is a real bug and propagates as a 500 so that it is seen.

The operator pages answer different questions. **Liveness** ("is the process running?") is a constant. **Readiness** ("should traffic be sent here right now?") depends on the circuit breakers: with the primary model's breaker open the service is alive but degraded, so a load balancer should divert traffic while a supervisor should **not** restart it. The **dashboard** turns the last 200 requests into a table and a list of fired alerts, and **escapes** everything. **Rollback** is the one route that changes state, so it is closed when no token is configured and refuses a wrong one.

## Code

```python
@app.middleware("http")
async def request_id(request, call_next):
    incoming = request.headers.get("x-request-id", "")
    request.state.request_id = incoming if re.fullmatch(r"[\w-]{1,64}", incoming) else uuid.uuid4().hex[:12]
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response

@app.post("/ask")
def ask(body: AskRequest, request: Request):
    rid = request.state.request_id
    if rate_limiter is not None:
        wait = rate_limiter.take(body.user_id)
        if wait > 0:
            seconds = max(1, math.ceil(wait))
            pipeline.metrics.inc("requests_total", status="429")
            return JSONResponse(status_code=429, headers={"Retry-After": str(seconds)},
                                content={"error": "rate_limited", "retry_after_s": seconds, "request_id": rid})
    try:
        out = pipeline.ask(body.user_id, body.question, rid)
    except Exception as exc:
        if not (hasattr(exc, "status") and hasattr(exc, "code")):
            raise
        return JSONResponse(status_code=exc.status, content={"error": exc.code, "message": str(exc), "request_id": rid})
    trace = out.pop("trace")
    out["spans_ms"] = {s.name: round(s.duration * 1000, 1) for s in trace.spans}
    return JSONResponse(content=out, headers={"X-Cost-USD": str(out["cost_usd"]), "X-Cache": "hit" if out["cache_hit"] else "miss"})
```

The other routes are in `reference.py` (about 30 lines in all).

## Cost

Every request does `O(1)` work in the route plus whatever the pipeline does (one model call on a miss, none on a hit). `/dashboard` is `O(200)` per page view; a real deployment serves the same numbers from the metrics system instead of recomputing them from a Python list.

## Another way

Register an `exception_handler` for the pipeline's service error (the chapter does) so that every route maps errors the same way; use `Depends` for the rate limiter so that it is declared once; return Pydantic response models so that FastAPI documents the contract at `/docs`. For the dashboard use a template engine with auto-escaping (Jinja2) instead of f-strings: escaping then happens by default, not by discipline. Behind several workers, the rate limiter and the cache must be shared (Redis) and `/metrics` must be scraped per process *(general knowledge)*.
