import argparse
import json
import math
import sys
import tomllib
from dataclasses import dataclass


@dataclass(frozen=True)
class Model:
    name: str
    input_per_m: float
    output_per_m: float
    ttft_s: float
    tokens_per_s: float
    context_window: int
    cached_input_per_m: float | None = None


@dataclass(frozen=True)
class Spec:
    system_tokens: int = 0
    context_tokens: int = 0
    user_tokens: int = 0
    history_tokens: int = 0
    output_tokens: int = 0
    calls_per_day: int = 0
    cached_share: float = 0.0
    retry_overhead: float = 0.0
    peak_factor: float = 1.0

    @property
    def input_tokens(self):
        return 0


def estimate_tokens(text, method="chars4"):
    return 0


def token_range(text):
    return (0, 0, 0)


def load_models(path):
    return [], False


def call_cost(model, input_tokens, output_tokens, cached_tokens=0):
    return 0.0


def call_latency(model, output_tokens):
    return 0.0


def estimate(spec, model, days=30):
    return {}


def compare(spec, models):
    return []


def verdict(row, budget_month=None, max_latency_s=None):
    return True, "ok"


def main(argv=None):
    return 0
