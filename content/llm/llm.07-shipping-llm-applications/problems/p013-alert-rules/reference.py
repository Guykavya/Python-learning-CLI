import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RequestRecord:
    ok: bool
    latency_s: float
    cost: float
    cache_hit: bool = False
    refused: bool = False
    cited: bool = True


@dataclass(frozen=True)
class AlertRule:
    name: str
    metric: str             # a key of window_stats: "p95_latency_s", "error_rate", "cost_per_1k", "citation_rate", ...
    direction: str          # "above" or "below"
    threshold: float
    min_requests: int = 20  # do not alert on a handful of requests


def percentile(values, p):
    """Nearest-rank percentile (your answer to p009)."""
    ordered = sorted(values)
    return ordered[max(1, math.ceil(p * len(ordered) / 100)) - 1]


METRICS = ("error_rate", "p50_latency_s", "p95_latency_s", "p99_latency_s", "cost_per_1k", "cache_hit_rate", "citation_rate", "refusal_rate")


def window_stats(records):
    n = len(records)
    if n == 0:
        return {"n": 0}
    answered = [r for r in records if r.ok]
    real = [r for r in answered if not r.refused]
    latencies = [r.latency_s for r in records]
    return {
        "n": n,
        "error_rate": (n - len(answered)) / n,
        "p50_latency_s": percentile(latencies, 50),
        "p95_latency_s": percentile(latencies, 95),
        "p99_latency_s": percentile(latencies, 99),
        "cost_per_1k": sum(r.cost for r in records) / n * 1000,
        "cache_hit_rate": sum(r.cache_hit for r in records) / n,
        "citation_rate": sum(r.cited for r in real) / len(real) if real else 1.0,
        "refusal_rate": sum(r.refused for r in answered) / len(answered) if answered else 0.0,
    }


def evaluate_alerts(records, rules):
    stats = window_stats(records)
    fired = []
    for rule in rules:
        if rule.direction not in ("above", "below"):
            raise ValueError(f"{rule.name}: direction must be 'above' or 'below', not {rule.direction!r}")
        if rule.metric not in METRICS:
            raise ValueError(f"{rule.name}: unknown metric {rule.metric!r}")
        if stats["n"] == 0 or stats["n"] < rule.min_requests:
            continue
        value = stats[rule.metric]
        if (rule.direction == "above" and value > rule.threshold) or (rule.direction == "below" and value < rule.threshold):
            fired.append({"name": rule.name, "metric": rule.metric, "value": value, "threshold": rule.threshold, "direction": rule.direction})
    return fired
