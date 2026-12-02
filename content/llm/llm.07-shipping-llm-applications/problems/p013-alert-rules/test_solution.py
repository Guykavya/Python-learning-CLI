import pytest
from solution import AlertRule, RequestRecord, evaluate_alerts, window_stats


def R(ok=True, latency=0.4, cost=0.001, hit=False, refused=False, cited=True):
    return RequestRecord(ok, latency, cost, hit, refused, cited)


def ten_requests():
    """Hand-checked window. Sorted latencies: 0.2 0.4 0.4 0.6 0.6 0.6 0.8 1.0 2.0 4.0 (the 4.0 s request failed)."""
    return [
        R(latency=0.2, hit=True, cost=0.0), R(latency=0.4), R(latency=0.4, refused=True, cited=False), R(latency=0.6), R(latency=0.6, hit=True, cost=0.0),
        R(latency=0.6, cited=False), R(latency=0.8, refused=True, cited=False), R(latency=1.0), R(latency=2.0, hit=True, cost=0.0), R(ok=False, latency=4.0, cost=0.0),
    ]


def test_window_stats_of_ten_hand_checked_requests():
    s = window_stats(ten_requests())
    assert s["n"] == 10, "window_stats counts all requests in the window: n must be 10."
    assert s["error_rate"] == pytest.approx(0.1), "1 failed request out of 10."
    assert s["p50_latency_s"] == 0.6, "nearest rank: ceil(0.5 x 10) = 5, the 5th smallest latency is 0.6."
    assert s["p95_latency_s"] == 4.0, "ceil(9.5) = 10: the 10th value, 4.0 (the failed request counts: its latency is real)."
    assert s["p99_latency_s"] == 4.0, "nearest rank p99 of ten values is the 10th (largest) value: 4.0."
    assert s["cost_per_1k"] == pytest.approx(0.006 / 10 * 1000), "6 requests cost 0.001 each (hits and the failure cost 0): 0.006 / 10 x 1000 = 0.6 dollars per 1,000."
    assert s["cache_hit_rate"] == pytest.approx(0.3), "3 of 10 are hits."
    assert s["refusal_rate"] == pytest.approx(2 / 9), "refusals are counted among the 9 requests that were answered (ok), 2 of them refused: 2/9."
    assert s["citation_rate"] == pytest.approx(6 / 7), "citations are counted among answered, NOT refused requests: 9 - 2 = 7, and one of them did not cite: 6/7."


def test_window_stats_has_exactly_the_documented_keys():
    assert set(window_stats(ten_requests())) == {"n", "error_rate", "p50_latency_s", "p95_latency_s", "p99_latency_s", "cost_per_1k", "cache_hit_rate", "citation_rate", "refusal_rate"}, "window_stats must return exactly the documented keys, no more and no fewer."


def test_empty_window_and_degenerate_windows():
    assert window_stats([]) == {"n": 0}, "an empty window is {'n': 0} (no division by zero)."
    only_failures = window_stats([R(ok=False, latency=1.0, cost=0.0)] * 3)
    assert only_failures["error_rate"] == 1.0 and only_failures["citation_rate"] == 1.0 and only_failures["refusal_rate"] == 0.0, (
        "with no answered requests there is nothing to complain about: citation_rate 1.0 and refusal_rate 0.0 (not a crash, not 0.0 citations which would fire every alert during an outage).")
    all_refused = window_stats([R(refused=True, cited=False)] * 4)
    assert all_refused["citation_rate"] == 1.0 and all_refused["refusal_rate"] == 1.0, "refusals are not counted when judging citations."


def test_the_example_of_the_statement():
    records = [R(latency=0.4)] * 19 + [R(latency=9.0)]
    s = window_stats(records)
    assert s["p95_latency_s"] == 0.4 and s["p99_latency_s"] == 9.0, "with 20 requests, p95 is the 19th value (0.4) and p99 the 20th (9.0): nearest rank rounds up."
    assert evaluate_alerts(records, [AlertRule("slow", "p99_latency_s", "above", 2.0)]) == [
        {"name": "slow", "metric": "p99_latency_s", "value": 9.0, "threshold": 2.0, "direction": "above"}], "the alert reports the value and the threshold it crossed."


def test_a_rule_needs_its_minimum_number_of_requests():
    records = [R(latency=9.0)] * 5
    assert evaluate_alerts(records, [AlertRule("slow", "p95_latency_s", "above", 2.0)]) == [], "5 requests are fewer than the default minimum of 20: nobody is paged for five unlucky requests."
    assert len(evaluate_alerts(records, [AlertRule("slow", "p95_latency_s", "above", 2.0, min_requests=5)])) == 1, "with min_requests=5 the same window fires."
    assert evaluate_alerts([], [AlertRule("e", "error_rate", "above", 0.0, min_requests=0)]) == [], "an empty window never fires."


def test_direction_above_and_below():
    records = ten_requests()
    rules = [AlertRule("slow", "p95_latency_s", "above", 2.0, 10), AlertRule("citations_dropped", "citation_rate", "below", 0.9, 10),
             AlertRule("fast_enough", "p95_latency_s", "below", 2.0, 10), AlertRule("citations_fine", "citation_rate", "above", 0.9, 10)]
    fired = evaluate_alerts(records, rules)
    assert [a["name"] for a in fired] == ["slow", "citations_dropped"], (
        f"p95 is 4.0 (above 2.0: 'slow' fires, 'fast_enough' must not) and citation_rate is 0.857 (below 0.9: 'citations_dropped' fires, 'citations_fine' must not). Got {[a['name'] for a in fired]}")
    assert fired[1]["value"] == pytest.approx(6 / 7) and fired[1]["threshold"] == 0.9 and fired[1]["direction"] == "below", "the second alert is citation_rate: value 6/7, threshold 0.9, direction 'below'."


def test_equal_to_the_threshold_does_not_fire():
    records = [R(latency=2.0)] * 20
    assert evaluate_alerts(records, [AlertRule("a", "p95_latency_s", "above", 2.0), AlertRule("b", "p95_latency_s", "below", 2.0)]) == [], "a value exactly on the threshold is neither above nor below."


def test_rules_are_reported_in_rule_order():
    records = ten_requests()
    rules = [AlertRule("z_errors", "error_rate", "above", 0.05, 10), AlertRule("a_slow", "p50_latency_s", "above", 0.5, 10), AlertRule("m_cost", "cost_per_1k", "above", 0.5, 10)]
    assert [a["name"] for a in evaluate_alerts(records, rules)] == ["z_errors", "a_slow", "m_cost"], "keep the order of the rules, do not sort."


def test_a_typo_in_a_rule_is_an_error_not_a_silent_no_alert():
    records = ten_requests()
    with pytest.raises(ValueError):
        evaluate_alerts(records, [AlertRule("typo", "p95_latency", "above", 2.0, 10)])
    with pytest.raises(ValueError):
        evaluate_alerts(records, [AlertRule("typo", "p95_latency_s", "over", 2.0, 10)])


def test_a_quality_regression_that_http_cannot_see():
    """HTTP 200 and fast, but the model stopped citing: only the quality rule fires."""
    records = [R(latency=0.3, cited=False)] * 12 + [R(latency=0.3)] * 8
    rules = [AlertRule("slow", "p95_latency_s", "above", 2.0), AlertRule("errors", "error_rate", "above", 0.05), AlertRule("citations_dropped", "citation_rate", "below", 0.9)]
    assert [a["name"] for a in evaluate_alerts(records, rules)] == ["citations_dropped"], "errors and latency are fine, citation_rate is 8/20 = 0.4: exactly one alert."
