from dataclasses import dataclass

import pytest

from solution import estimate


@dataclass(frozen=True)
class Price:
    input_per_m: float
    output_per_m: float
    cached_input_per_m: float = None


@dataclass(frozen=True)
class Speed:
    ttft_s: float
    tokens_per_s: float


SMALL, SMALL_SPEED = Price(1.0, 5.0, 0.1), Speed(0.3, 120)
MEDIUM, MEDIUM_SPEED = Price(3.0, 15.0, 0.3), Speed(0.5, 70)
LARGE, LARGE_SPEED = Price(15.0, 75.0, 1.5), Speed(1.0, 40)


def test_the_chapter_numbers():
    for price, speed, month, lat, conc in [(SMALL, SMALL_SPEED, 217.35, 2.3833333, 0.4414), (MEDIUM, MEDIUM_SPEED, 652.05, 4.0714286, 0.7541), (LARGE, LARGE_SPEED, 3260.25, 7.25, 1.3426)]:
        e = estimate(2000, 2200, 250, price, speed)
        assert e["per_month"] == pytest.approx(month, rel=1e-9), "per call x (1 + retries) x calls per day x 30."
        assert e["latency_s"] == pytest.approx(lat, rel=1e-6), "latency = time to first token + output tokens / speed."
        assert e["peak_per_s"] == pytest.approx(2000 / 86400 * 8, rel=1e-12), "peak rate = average calls per second x peak factor."
        assert e["peak_concurrent"] == pytest.approx(conc, rel=1e-3), "Little's law: calls in flight = peak rate x latency."


def test_keys_and_the_relations_between_them():
    e = estimate(1000, 1000, 500, SMALL, SMALL_SPEED, retry_overhead=0.0)
    assert set(e) == {"per_call", "per_day", "per_month", "latency_s", "peak_per_s", "peak_concurrent"}, "estimate must return exactly the keys per_call, per_day, per_month, latency_s, peak_per_s and peak_concurrent: check for a missing or extra key."
    assert e["per_call"] == pytest.approx(0.0035) and e["per_day"] == pytest.approx(3.5) and e["per_month"] == pytest.approx(105.0), "Check the chain: per_day = per_call x calls per day, per_month = per_day x days (30 by default); retry_overhead 0.0 means no extra cost."
    assert estimate(1000, 1000, 500, SMALL, SMALL_SPEED, days=10)["per_month"] == pytest.approx(estimate(1000, 1000, 500, SMALL, SMALL_SPEED)["per_month"] / 3), "the `days` argument sets the length of the month."


def test_retries_and_traffic_scale_the_bill():
    base = estimate(1000, 1000, 500, SMALL, SMALL_SPEED, retry_overhead=0.0)["per_month"]
    assert estimate(1000, 1000, 500, SMALL, SMALL_SPEED, retry_overhead=0.5)["per_month"] == pytest.approx(1.5 * base), "retries add a fraction of extra cost."
    assert estimate(5000, 1000, 500, SMALL, SMALL_SPEED, retry_overhead=0.0)["per_month"] == pytest.approx(5 * base), "five times the traffic is five times the bill."


def test_caching_lowers_the_cost():
    e0 = estimate(1000, 2000, 100, MEDIUM, MEDIUM_SPEED, retry_overhead=0.0)
    e1 = estimate(1000, 2000, 100, MEDIUM, MEDIUM_SPEED, cached_share=0.5, retry_overhead=0.0)
    want = (1000 * 3.0 + 1000 * 0.3 + 100 * 15.0) / 1e6
    assert e1["per_call"] == pytest.approx(want), "half of the 2000 input tokens at the cached rate."
    assert e1["per_call"] < e0["per_call"], "Caching half of the input must make the call cheaper than no caching: the cached share is billed at the lower cached rate."


def test_the_output_length_changes_cost_and_latency():
    short = estimate(1000, 1000, 100, SMALL, SMALL_SPEED)
    long = estimate(1000, 1000, 500, SMALL, SMALL_SPEED)
    assert long["latency_s"] - short["latency_s"] == pytest.approx(400 / 120), "400 more output tokens at 120 tokens per second."
    assert long["per_month"] > short["per_month"], "A longer output must cost more per month: output tokens are billed too."


def test_cached_share_must_be_a_fraction():
    for bad in (-0.1, 1.1):
        with pytest.raises(ValueError):
            estimate(1000, 1000, 100, SMALL, SMALL_SPEED, cached_share=bad)
