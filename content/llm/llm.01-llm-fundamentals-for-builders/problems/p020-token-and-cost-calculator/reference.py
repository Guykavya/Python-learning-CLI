import argparse
import json
import math
import sys
import tomllib
from dataclasses import dataclass


def estimate_tokens(text, method="chars4"):
    if not text:
        return 0
    if method == "chars4":
        return math.ceil(len(text) / 4)
    if method == "words":
        return math.ceil(len(text.split()) / 0.75)
    if method == "bytes":
        return len(text.encode("utf-8"))
    raise ValueError(f"unknown method {method!r}; use chars4, words or bytes")


def token_range(text):
    low = len(text.split())
    expected = estimate_tokens(text, "chars4")
    high = estimate_tokens(text, "bytes")
    return min(low, expected), expected, max(high, expected)


@dataclass(frozen=True)
class Model:
    name: str
    input_per_m: float
    output_per_m: float
    ttft_s: float
    tokens_per_s: float
    context_window: int
    cached_input_per_m: float | None = None


def load_models(path):
    with open(path, "rb") as f:
        data = tomllib.load(f)
    models = []
    for name, row in data.get("models", {}).items():
        try:
            m = Model(name, float(row["input_per_m"]), float(row["output_per_m"]), float(row["ttft_s"]),
                      float(row["tokens_per_s"]), int(row["context_window"]),
                      float(row["cached_input_per_m"]) if "cached_input_per_m" in row else None)
        except KeyError as exc:
            raise ValueError(f"model {name!r} is missing the field {exc.args[0]!r}") from None
        if min(m.input_per_m, m.output_per_m, m.ttft_s) < 0 or m.tokens_per_s <= 0 or m.context_window <= 0:
            raise ValueError(f"model {name!r} has a negative price or a non-positive speed or window")
        models.append(m)
    if not models:
        raise ValueError("no [models.*] tables found in the file")
    return models, bool(data.get("illustrative", False))


def call_cost(model, input_tokens, output_tokens, cached_tokens=0):
    if not 0 <= cached_tokens <= input_tokens:
        raise ValueError("cached_tokens must be between 0 and input_tokens")
    rate = model.cached_input_per_m if model.cached_input_per_m is not None else model.input_per_m
    return ((input_tokens - cached_tokens) * model.input_per_m + cached_tokens * rate + output_tokens * model.output_per_m) / 1e6


def call_latency(model, output_tokens):
    return model.ttft_s + output_tokens / model.tokens_per_s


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
        return self.system_tokens + self.context_tokens + self.user_tokens + self.history_tokens


def estimate(spec, model, days=30):
    if not 0.0 <= spec.cached_share <= 1.0:
        raise ValueError("cached_share must be between 0 and 1")
    cached = int(spec.input_tokens * spec.cached_share)
    per_call = call_cost(model, spec.input_tokens, spec.output_tokens, cached) * (1 + spec.retry_overhead)
    latency = call_latency(model, spec.output_tokens)
    peak_rate = spec.calls_per_day / 86400 * spec.peak_factor
    return {"model": model.name, "per_call": per_call, "per_day": per_call * spec.calls_per_day,
            "per_month": per_call * spec.calls_per_day * days, "latency_s": latency,
            "peak_per_s": peak_rate, "peak_concurrent": peak_rate * latency,
            "fits_context": spec.input_tokens + spec.output_tokens <= model.context_window}


def compare(spec, models):
    return sorted((estimate(spec, m) for m in models), key=lambda r: r["per_month"])


def verdict(row, budget_month=None, max_latency_s=None):
    problems = []
    if not row["fits_context"]:
        problems.append("does not fit the context window")
    if budget_month is not None and row["per_month"] > budget_month:
        problems.append(f"over budget (${row['per_month']:,.2f} > ${budget_month:,.2f})")
    if max_latency_s is not None and row["latency_s"] > max_latency_s:
        problems.append(f"too slow ({row['latency_s']:.1f}s > {max_latency_s}s)")
    return (not problems), ("ok" if not problems else "; ".join(problems))


def format_table(rows, budget_month=None, max_latency_s=None):
    lines = [f"{'model':<10}{'$/call':>10}{'$/day':>10}{'$/month':>11}{'latency s':>11}{'peak conc.':>11}  verdict"]
    for r in rows:
        ok, why = verdict(r, budget_month, max_latency_s)
        lines.append(f"{r['model']:<10}{r['per_call']:>10.5f}{r['per_day']:>10.2f}{r['per_month']:>11,.2f}"
                     f"{r['latency_s']:>11.2f}{r['peak_concurrent']:>11.2f}  {'PASS' if ok else 'FAIL'}: {why}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Estimate the cost and latency of an LLM feature.")
    ap.add_argument("spec")
    ap.add_argument("--models", required=True)
    ap.add_argument("--budget", type=float)
    ap.add_argument("--max-latency", type=float)
    args = ap.parse_args(argv)
    with open(args.spec, encoding="utf-8") as f:
        spec = Spec(**json.load(f))
    models, illustrative = load_models(args.models)
    rows = compare(spec, models)
    if illustrative:
        print("WARNING: the prices in this models file are ILLUSTRATIVE placeholders. Put real prices in it before deciding anything.\n")
    print(f"input {spec.input_tokens} tokens + output {spec.output_tokens} tokens per call, {spec.calls_per_day} calls/day\n")
    print(format_table(rows, args.budget, args.max_latency))
    passing = [r for r in rows if verdict(r, args.budget, args.max_latency)[0]]
    print(f"\n{len(passing)} of {len(rows)} models meet the limits" + (f"; cheapest: {passing[0]['model']}" if passing else ""))
    return 0 if passing else 1


if __name__ == "__main__":
    sys.exit(main())
