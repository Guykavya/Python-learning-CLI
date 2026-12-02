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


def window_stats(records):
    raise NotImplementedError


def evaluate_alerts(records, rules):
    raise NotImplementedError
