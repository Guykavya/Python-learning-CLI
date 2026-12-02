## Hint 1

Split the service into the parts that **must be decided by the HTTP layer** and the parts the pipeline already does. The pipeline caches, calls the model, records metrics and logs. What is left for you? Make a list from the table of routes: which of them are one-liners that call something that exists (`/metrics`, `/health/live`), and which have rules of their own (`/ask`, `/health/ready`, `/dashboard`, `/admin/rollback`)?

## Hint 2

Write the routes in this order, running the tests after each: (1) the request-id middleware and `/health/live`; (2) `/metrics` and `/admin/rollback`; (3) `/health/ready` (build `{id: backend.breaker_state}` from `router._reliable`); (4) `/ask` without rate limit, error mapping and `spans_ms`, then the 429 branch; (5) `/dashboard`. Use a pydantic model for the body so that FastAPI itself returns the 422 before your function runs. For the pipeline's failure, catch `Exception`, re-raise it unless it has `.status` and `.code`, and build the JSON yourself.

## Hint 3

```text
middleware: rid = incoming if re.fullmatch(r"[\w-]{1,64}", incoming) else uuid4().hex[:12]; request.state.request_id = rid; response.headers["X-Request-ID"] = rid
/ask:   rid = request.state.request_id
        if rate_limiter and (wait := rate_limiter.take(user)) > 0: seconds = max(1, ceil(wait)); metrics.inc("requests_total", status="429"); return JSONResponse(429, ..., headers={"Retry-After": str(seconds)})
        try: out = pipeline.ask(user, question, rid)
        except Exception as exc: if not (hasattr(exc,"status") and hasattr(exc,"code")): raise; return JSONResponse(exc.status, {"error": exc.code, "message": str(exc), "request_id": rid})
        trace = out.pop("trace"); out["spans_ms"] = {s.name: round(s.duration * 1000, 1) for s in trace.spans}
        return JSONResponse(out, headers={"X-Cost-USD": str(out["cost_usd"]), "X-Cache": "hit" if out["cache_hit"] else "miss"})
/health/ready: states = {mid: rb.breaker_state for mid, rb in router._reliable.items()}; 503 if "open" in states.values()
/dashboard: rows from window_stats(pipeline.records[-200:]) and alerts from evaluate_alerts(...), every value through html.escape
/admin/rollback: if not admin_token or header != admin_token: 403 else router.rollback()
```
