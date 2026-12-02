import pytest
from solution import Metrics


def lines(m):
    return m.render().splitlines()


def test_the_example_of_the_statement_line_by_line():
    m = Metrics()
    m.inc("requests_total", {"status": "200"})
    m.inc("cost_dollars_total", {"model": "kestrel-chat@2025-01-15"}, amount=0.5)
    m.inc("requests_total", {"status": "200"})
    for v in (0.25, 0.5, 2.0, 7.5):
        m.observe("request_latency_seconds", v)
    assert lines(m) == [
        "# TYPE cost_dollars_total counter",
        'cost_dollars_total{model="kestrel-chat@2025-01-15"} 0.5',
        "# TYPE request_latency_seconds histogram",
        'request_latency_seconds_bucket{le="0.1"} 0',
        'request_latency_seconds_bucket{le="0.5"} 2',
        'request_latency_seconds_bucket{le="1.0"} 2',
        'request_latency_seconds_bucket{le="5.0"} 3',
        'request_latency_seconds_bucket{le="+Inf"} 4',
        "request_latency_seconds_sum 10.25",
        "request_latency_seconds_count 4",
        "# TYPE requests_total counter",
        'requests_total{status="200"} 2',
    ], ("compare with the example in problem.md: families sorted by name, a # TYPE line first, buckets cumulative with le last, then _sum and _count. "
        "A value of exactly 0.5 belongs to the le=\"0.5\" bucket (at most).")
    assert m.render().endswith("\n"), "the text ends with a newline."


def test_nothing_recorded_is_an_empty_string():
    assert Metrics().render() == "", "no metrics, no lines, not even a newline."


def test_counters_sum_up_and_whole_numbers_have_no_decimal_point():
    m = Metrics()
    m.inc("tokens_total")
    m.inc("tokens_total", amount=210)
    m.inc("cost_dollars_total", amount=0.25)
    m.inc("cost_dollars_total", amount=0.5)
    assert lines(m) == ["# TYPE cost_dollars_total counter", "cost_dollars_total 0.75", "# TYPE tokens_total counter", "tokens_total 211"], (
        "no labels means no braces; 211 is written '211', not '211.0'; 0.75 stays '0.75'.")


def test_labels_are_sorted_by_name_and_series_are_sorted():
    m = Metrics()
    m.inc("requests_total", {"status": "503", "model": "b"})
    m.inc("requests_total", {"status": "200", "model": "b"})
    m.inc("requests_total", {"model": "a", "status": "200"})
    assert lines(m)[1:] == ['requests_total{model="a",status="200"} 1', 'requests_total{model="b",status="200"} 1', 'requests_total{model="b",status="503"} 1'], (
        "inside the braces the labels are sorted by name (model before status) whatever order the dict had, and the series are sorted by their labels.")


def test_the_same_labels_in_another_order_are_one_series():
    m = Metrics()
    m.inc("requests_total", {"a": "1", "b": "2"})
    m.inc("requests_total", {"b": "2", "a": "1"})
    assert lines(m)[1:] == ['requests_total{a="1",b="2"} 2'], "{'a': 1, 'b': 2} and {'b': 2, 'a': 1} are the same series: build the key from the SORTED labels."


def test_label_values_are_escaped():
    m = Metrics()
    m.inc("odd_total", {"q": 'say "hi"'})
    m.inc("odd_total", {"q": "back\\slash"})
    m.inc("odd_total", {"q": "two\nlines"})
    assert lines(m)[1:] == ['odd_total{q="back\\\\slash"} 1', 'odd_total{q="say \\"hi\\""} 1', 'odd_total{q="two\\nlines"} 1'], (
        'a label value is written with \\ as \\\\, " as \\" and a newline as \\n; an unescaped quote ends the value early and breaks the whole page.')


def test_a_label_value_that_is_a_number_is_written_as_text():
    m = Metrics()
    m.inc("requests_total", {"status": 200})
    assert lines(m)[1] == 'requests_total{status="200"} 1', "label values are always quoted text."


def test_histograms_with_labels_put_le_last_and_keep_series_apart():
    m = Metrics()
    m.observe("latency_seconds", 0.05, {"model": "mini"})
    m.observe("latency_seconds", 3.0, {"model": "chat"})
    m.observe("latency_seconds", 0.75, {"model": "chat"})
    assert lines(m) == [
        "# TYPE latency_seconds histogram",
        'latency_seconds_bucket{model="chat",le="0.1"} 0', 'latency_seconds_bucket{model="chat",le="0.5"} 0',
        'latency_seconds_bucket{model="chat",le="1.0"} 1', 'latency_seconds_bucket{model="chat",le="5.0"} 2',
        'latency_seconds_bucket{model="chat",le="+Inf"} 2', 'latency_seconds_sum{model="chat"} 3.75', 'latency_seconds_count{model="chat"} 2',
        'latency_seconds_bucket{model="mini",le="0.1"} 1', 'latency_seconds_bucket{model="mini",le="0.5"} 1',
        'latency_seconds_bucket{model="mini",le="1.0"} 1', 'latency_seconds_bucket{model="mini",le="5.0"} 1',
        'latency_seconds_bucket{model="mini",le="+Inf"} 1', 'latency_seconds_sum{model="mini"} 0.05', 'latency_seconds_count{model="mini"} 1',
    ], "each label set is its own histogram: buckets, +Inf, _sum and _count, with `le` after the other labels."


def test_a_value_above_every_bound_only_lands_in_plus_inf():
    m = Metrics()
    m.observe("t_seconds", 60.0)
    got = [l for l in lines(m) if "_bucket" in l]
    assert got[-1] == 't_seconds_bucket{le="+Inf"} 1' and all(l.endswith(" 0") for l in got[:-1]), "a 60 s request is above every bound: all finite buckets stay 0, +Inf counts it."


def test_render_does_not_change_the_numbers():
    m = Metrics()
    m.inc("requests_total")
    m.observe("t_seconds", 0.2)
    first = m.render()
    assert m.render() == first, "rendering twice gives the same text: render only reads."
    m.inc("requests_total")
    assert "requests_total 2" in m.render(), "later increments show up in the next render."


@pytest.mark.parametrize("call", [lambda m: m.inc("requests"), lambda m: m.inc("latency_seconds", {"a": "b"}), lambda m: m.observe("errors_total", 1.0), lambda m: m.inc("x_total", amount=-1)])
def test_misuse_raises_value_error(call):
    with pytest.raises(ValueError):
        call(Metrics())
