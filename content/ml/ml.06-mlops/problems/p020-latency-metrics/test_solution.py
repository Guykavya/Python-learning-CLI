import random

from fastapi.testclient import TestClient

from solution import LatencyRecorder, make_metrics_app


def filled(n, maxlen=1000):
    r = LatencyRecorder(maxlen=maxlen)
    for ms in range(1, n + 1):
        r.record(ms)
    return r


def test_nearest_rank_percentiles():
    r = filled(100)
    assert (r.percentile(50), r.percentile(95), r.percentile(99), r.percentile(100)) == (50, 95, 99, 100), \
        "Nearest rank: with the values 1..100, p50 is 50 and p95 is 95 (the value at rank ceil(q * n / 100) of the sorted list)."
    r = LatencyRecorder(maxlen=10)
    for ms in (10, 20, 30, 40):
        r.record(ms)
    assert (r.percentile(50), r.percentile(75), r.percentile(95), r.percentile(1)) == (20, 30, 40, 10), \
        "n=4: rank ceil(0.5*4)=2 -> 20, ceil(0.75*4)=3 -> 30, ceil(0.95*4)=4 -> 40, ceil(0.01*4)=1 -> 10."


def test_order_of_arrival_does_not_matter():
    values = list(range(1, 201))
    random.Random(0).shuffle(values)
    r = LatencyRecorder(maxlen=500)
    for v in values:
        r.record(v)
    assert (r.percentile(50), r.percentile(95)) == (100, 190), "Sort the kept values before taking the rank."


def test_only_the_last_maxlen_values_count_for_percentiles():
    r = filled(100, maxlen=10)          # keeps 91..100
    assert (r.percentile(50), r.percentile(95), r.percentile(100)) == (95, 100, 100), "Keep only the last maxlen latencies (a deque with maxlen)."
    assert "churn_request_latency_ms_count 100" in r.metrics_text(), "The histogram counts every request since the start, not only the kept ones."


def test_no_values_gives_none():
    assert LatencyRecorder(maxlen=5).percentile(95) is None, "With nothing recorded there is no percentile: return None."


def test_the_metrics_text_of_the_example():
    r = LatencyRecorder(maxlen=100, buckets=(5, 10))
    for ms in (3, 7, 7, 20):
        r.record(ms)
    assert r.metrics_text() == (
        "# TYPE churn_request_latency_ms histogram\n"
        'churn_request_latency_ms_bucket{le="5"} 1\n'
        'churn_request_latency_ms_bucket{le="10"} 3\n'
        'churn_request_latency_ms_bucket{le="+Inf"} 4\n'
        "churn_request_latency_ms_sum 37.000\n"
        "churn_request_latency_ms_count 4\n"
    ), "The text must match the format exactly: cumulative bucket lines, a +Inf line, the sum with 3 decimals, the count, and a final newline."


def test_a_value_on_the_border_belongs_to_that_bucket():
    r = LatencyRecorder(maxlen=10, buckets=(5, 10))
    for ms in (5, 10, 10.5):
        r.record(ms)
    text = r.metrics_text()
    assert 'bucket{le="5"} 1' in text and 'bucket{le="10"} 2' in text and 'bucket{le="+Inf"} 3' in text, "A latency equal to the bound counts in that bucket (<=): 5 -> le=5, 10 -> le=10."


def test_the_default_buckets_and_cumulative_counts():
    r = filled(300)
    counts = [int(l.split()[-1]) for l in r.metrics_text().splitlines() if "_bucket" in l]
    assert len(counts) == 8, "Seven default buckets plus +Inf."
    assert counts == sorted(counts) and counts[-1] == 300, "Bucket counts are cumulative (never decrease) and +Inf equals the total count."
    assert counts[:7] == [5, 10, 25, 50, 100, 250, 300], f"With latencies 1..300 the cumulative counts are [5, 10, 25, 50, 100, 250, 300]; got {counts[:7]}."


def test_the_empty_recorder_prints_zeros():
    text = LatencyRecorder(maxlen=3, buckets=(5,)).metrics_text()
    assert text.splitlines()[-3:] == ['churn_request_latency_ms_bucket{le="+Inf"} 0', "churn_request_latency_ms_sum 0.000", "churn_request_latency_ms_count 0"], "An empty recorder still prints every line, with zeros."


def test_the_metrics_endpoint_serves_the_text_as_plain_text():
    r = filled(20)
    client = TestClient(make_metrics_app(r))
    resp = client.get("/metrics")
    assert resp.status_code == 200, "GET /metrics must exist."
    assert resp.headers["content-type"].startswith("text/plain"), f"Return PlainTextResponse (text/plain); got {resp.headers['content-type']}."
    assert resp.text == r.metrics_text(), "The body is exactly recorder.metrics_text()."
    r.record(7)
    assert client.get("/metrics").text == r.metrics_text(), "The endpoint reads the recorder on every request, not once at start."
