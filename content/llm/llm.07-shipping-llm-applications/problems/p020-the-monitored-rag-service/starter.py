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
    """Build the service. See problem.md for the routes and the objects you are given."""
    app = FastAPI(title="Kestrel QA service")

    # TODO: a middleware that gives every response an X-Request-ID header (keep a safe incoming one, otherwise make a new one)
    # TODO: POST /ask, GET /health/live, GET /health/ready, GET /metrics, GET /dashboard, POST /admin/rollback

    return app
