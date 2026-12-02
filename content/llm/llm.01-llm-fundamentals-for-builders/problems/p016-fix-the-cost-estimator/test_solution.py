from dataclasses import dataclass

import pytest

from solution import call_cost, call_latency, estimate


@dataclass(frozen=True)
class Price:
    input_per_m: float
    output_per_m: float
    cached_input_per_m: float = None


@dataclass(frozen=True)
class Speed:
    ttft_s: float
    tokens_per_s: float


P1 = Price(1.0, 5.0, 0.1)
S1 = Speed(0.3, 120)


def test_bug_units_prices_are_per_million_tokens_not_per_thousand():
    assert call_cost(2200, 250, P1) == pytest.approx(0.00345, rel=1e-9), "1000 times too large? Prices are quoted per MILLION tokens: divide by 1e6, not 1e3."


def test_bug_cached_tokens_must_not_be_billed_twice():
    full = call_cost(1000, 0, P1)
    all_cached = call_cost(1000, 0, P1, 1000)
    assert all_cached == pytest.approx(0.1 * full, rel=1e-9), "cached tokens are part of the input: bill (in_tok - cached_tok) at the full rate and cached_tok at the cached rate, not all of in_tok at the full rate AND the cached ones again."
    assert call_cost(1000, 100, P1, 500) == pytest.approx(0.00105, rel=1e-9), "500 cached tokens must be billed at the cached rate and only the other 500 at the full rate, plus 100 output tokens."


def test_bug_latency_forgets_the_time_to_the_first_token():
    assert call_latency(250, S1) == pytest.approx(0.3 + 250 / 120, rel=1e-9), "latency = time to first token + output tokens / speed."


def test_the_estimate_end_to_end():
    e = estimate(2000, 2200, 250, P1, S1)
    assert e["per_month"] == pytest.approx(217.35, rel=1e-9), "Check the whole chain: per_call x calls_per_day x days x (1 + retry overhead)."
    assert e["latency_s"] == pytest.approx(2.3833333, rel=1e-6), "Latency is the time to the first token plus output tokens divided by the output speed."
    assert e["peak_concurrent"] == pytest.approx(2000 / 86400 * 8 * (0.3 + 250 / 120), rel=1e-9), "Peak concurrency follows Little law: peak calls per second x latency (peak = average rate x peak factor)."
    c = estimate(2000, 2200, 250, P1, S1, cached_share=0.5)
    assert c["per_call"] == pytest.approx((1100 * 1.0 + 1100 * 0.1 + 250 * 5.0) / 1e6 * 1.05, rel=1e-9), "With cached_share=0.5 half of the input is billed at the cached rate, then the retry overhead multiplies the total."


def test_no_cached_rate_means_the_full_rate():
    plain = Price(1.0, 5.0)
    assert call_cost(1000, 100, plain, 900) == pytest.approx(call_cost(1000, 100, plain), rel=1e-12), "When the price has no cached rate, cached tokens must be billed at the full rate (not at zero)."
