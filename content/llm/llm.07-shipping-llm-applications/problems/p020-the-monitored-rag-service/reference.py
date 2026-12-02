import html
import math
import re
import uuid

from fastapi import FastAPI, Header, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field


# ---- given: the window statistics and alert evaluation of the chapter (observability.py), reused as they are ----------------------------
def percentile(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def window_stats(records):
    n = len(records)
    if not n:
        return {"n": 0}
    answered = [r for r in records if r.ok]
    return {"n": n, "error_rate": 1 - len(answered) / n, "p50_latency_s": percentile([r.latency_s for r in records], 50),
            "p95_latency_s": percentile([r.latency_s for r in records], 95), "p99_latency_s": percentile([r.latency_s for r in records], 99),
            "cost_per_1k": sum(r.cost for r in records) / n * 1000, "cache_hit_rate": sum(r.cache_hit for r in records) / n,
            "citation_rate": (sum(r.cited for r in answered if not r.refused) / max(1, sum(1 for r in answered if not r.refused))),
            "refusal_rate": sum(r.refused for r in answered) / max(1, len(answered)), "fallback_rate": sum(r.fallback for r in records) / n}


def evaluate_alerts(records, rules):
    stats = window_stats(records)
    fired = []
    for r in rules:
        if stats["n"] < r.min_requests:
            continue
        value = stats[r.metric]
        if (r.op == ">" and value > r.threshold) or (r.op == "<" and value < r.threshold):
            fired.append(f"{r.name}: {r.metric} = {value:.3f} {r.op} {r.threshold}")
    return fired


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    user_id: str = Field(min_length=1, max_length=64, pattern=r"^[\w.@-]+$")


def create_app(pipeline, router, clock, rate_limiter=None, rules=None, admin_token=None):
    rules = list(rules or [])
    app = FastAPI(title="Kestrel QA service")

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        incoming = request.headers.get("x-request-id", "")
        request.state.request_id = incoming if re.fullmatch(r"[\w-]{1,64}", incoming) else uuid.uuid4().hex[:12]     # a header is attacker-controlled text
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

    @app.get("/health/live")
    def live():
        return {"status": "ok"}

    @app.get("/health/ready")
    def ready():
        states = {model_id: backend.breaker_state for model_id, backend in router._reliable.items()}
        if any(state == "open" for state in states.values()):
            return JSONResponse(status_code=503, content={"status": "degraded", "breakers": states})
        return {"status": "ready", "breakers": states}

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics():
        return pipeline.metrics.render()

    @app.get("/dashboard", response_class=HTMLResponse)
    def dashboard():
        window = pipeline.records[-200:]
        rows = "".join(f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(f'{v:.4g}' if isinstance(v, float) else str(v))}</td></tr>" for k, v in window_stats(window).items())
        alerts = "".join(f"<li>{html.escape(a)}</li>" for a in evaluate_alerts(window, rules)) or "<li>none</li>"
        return f"<h1>Kestrel QA</h1><table>{rows}</table><h2>Alerts</h2><ul>{alerts}</ul>"

    @app.post("/admin/rollback")
    def rollback(x_admin_token: str = Header(default="")):
        if not admin_token or x_admin_token != admin_token:
            return JSONResponse(status_code=403, content={"error": "forbidden"})
        router.rollback()
        return {"stable": router.stable, "canary": router.canary}

    return app
