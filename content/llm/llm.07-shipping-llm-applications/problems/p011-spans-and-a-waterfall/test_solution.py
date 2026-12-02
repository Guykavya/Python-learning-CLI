import pytest

from conftest import VirtualClock
from solution import Trace


def request_trace():
    clock = VirtualClock()
    trace = Trace(clock)
    with trace.span("request"):
        with trace.span("retrieve"):
            clock.sleep(0.25)
        with trace.span("llm"):
            clock.sleep(0.5)
            with trace.span("parse"):
                clock.sleep(0.125)
    return trace, clock


def test_spans_are_recorded_in_start_order_with_depth_and_offsets():
    trace, _ = request_trace()
    got = [(s.name, s.depth, s.start, s.duration) for s in trace.spans]
    assert got == [("request", 0, 0.0, 0.875), ("retrieve", 1, 0.0, 0.25), ("llm", 1, 0.25, 0.625), ("parse", 2, 0.75, 0.125)], (
        f"expected (name, depth, start, duration): request 0 0.0 0.875 / retrieve 1 0.0 0.25 / llm 1 0.25 0.625 / parse 2 0.75 0.125. A span is appended when it STARTS (so the parent comes first), "
        f"its depth is the number of open spans around it, and `start` is seconds since the Trace was created. Got {got}")


def test_the_waterfall_text_is_exact():
    trace, _ = request_trace()
    assert trace.waterfall() == "\n".join([
        "request  +0ms  875ms",
        "  retrieve  +0ms  250ms",
        "  llm  +250ms  625ms",
        "    parse  +750ms  125ms",
    ]), "one line per span in start order: two spaces of indent per depth, the name, then '  +<start>ms  <duration>ms' (seconds x 1000, no decimals)."


def test_offsets_are_relative_to_the_moment_the_trace_was_created():
    clock = VirtualClock(start=1000.0)
    trace = Trace(clock)
    clock.sleep(0.5)
    with trace.span("late"):
        clock.sleep(0.25)
    assert trace.spans[0].start == 0.5 and trace.spans[0].duration == 0.25, "the clock started at 1000.0: offsets count from the Trace's creation, not from 0."
    assert trace.waterfall() == "late  +500ms  250ms", "the waterfall line is the name, +offset in ms and duration in ms: 'late  +500ms  250ms' (two spaces between the parts)."
    assert trace.total == 0.75, "total = seconds since the trace was created."


def test_the_with_statement_gives_the_span_object():
    clock = VirtualClock()
    trace = Trace(clock)
    with trace.span("llm") as s:
        clock.sleep(0.5)
        assert s is trace.spans[0] and s.name == "llm", "`as s` must give the Span that was appended to trace.spans."
    assert s.end == 0.5 and s.duration == 0.5 and s.error is False, "after the with block the span must have its end time, duration 0.5 s, and error False."


def test_an_exception_closes_the_span_marks_it_and_keeps_travelling():
    clock = VirtualClock()
    trace = Trace(clock)
    with pytest.raises(RuntimeError, match="provider down"):
        with trace.span("request"):
            with trace.span("llm"):
                clock.sleep(0.25)
                raise RuntimeError("provider down")
    llm = trace.spans[1]
    assert llm.error is True and llm.end == 0.25 and llm.duration == 0.25, "the failing span is closed at the moment of the failure and marked as an error."
    assert trace.spans[0].error is True and trace.spans[0].end == 0.25, "the exception passed through the parent span as well: it is an error too, and it is closed."
    assert trace.waterfall() == "request  +0ms  250ms  ERROR\n  llm  +0ms  250ms  ERROR", "an error span has the suffix '  ERROR'."


def test_after_a_handled_error_the_nesting_is_right_again():
    clock = VirtualClock()
    trace = Trace(clock)
    with trace.span("request"):
        try:
            with trace.span("cache"):
                raise KeyError("miss")
        except KeyError:
            pass
        with trace.span("llm"):
            clock.sleep(0.5)
    by_name = {s.name: s for s in trace.spans}
    assert by_name["cache"].error is True and by_name["llm"].error is False and by_name["request"].error is False, (
        "only the span the exception passed through is an error; the exception was handled inside 'request', so 'request' and 'llm' are fine.")
    assert by_name["llm"].depth == 1, "after the failed span the stack of open spans must be cleaned: 'llm' is a child of 'request' (depth 1), not of 'cache' (depth 2)."


def test_siblings_have_the_same_depth_and_sequential_offsets():
    clock = VirtualClock()
    trace = Trace(clock)
    for name in ("a", "b", "c"):
        with trace.span(name):
            clock.sleep(0.125)
    assert [(s.depth, s.start) for s in trace.spans] == [(0, 0.0), (0, 0.125), (0, 0.25)], "three top-level spans one after the other: depth 0 each, starts 0, 0.125, 0.25."


def test_an_empty_trace():
    trace = Trace(VirtualClock())
    assert trace.spans == [] and trace.waterfall() == "" and trace.total == 0.0, "no spans: an empty waterfall and a total of 0."
