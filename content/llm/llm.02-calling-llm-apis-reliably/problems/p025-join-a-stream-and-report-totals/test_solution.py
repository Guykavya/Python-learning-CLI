import httpx
import pytest

from conftest import FakeProvider, ok, parse_sse
from solution import StreamInterrupted, collect_stream

TEXT = "Streaming sends the reply in small pieces, so the user sees the first words quickly."


def events_for(step, max_tokens=100):
    p = FakeProvider([step])
    http = httpx.Client(transport=p.transport(), base_url="https://api.fake-llm.test")
    body = {"model": "fake-small", "max_tokens": max_tokens, "messages": [{"role": "user", "content": "hi"}], "stream": True}
    with http.stream("POST", "/v1/messages", json=body, headers={"x-api-key": "test-key"}) as resp:
        return list(parse_sse(resp.iter_lines()))


def test_a_complete_stream():
    r = collect_stream(events_for(ok(TEXT)))
    assert r == {"text": TEXT, "input_tokens": 5, "output_tokens": 21, "stop_reason": "end_turn"}, f"got {r}"


def test_a_capped_stream_reports_max_tokens():
    r = collect_stream(events_for(ok(TEXT), max_tokens=5))
    assert r["stop_reason"] == "max_tokens" and r["text"] == TEXT[:20] and r["output_tokens"] == 5, "A capped stream must report stop_reason max_tokens, the text that arrived, and the output token count."


def test_an_error_event_keeps_the_partial_text():
    with pytest.raises(StreamInterrupted) as e:
        collect_stream(events_for(ok(TEXT, fail_after=3)))
    assert e.value.partial_text == TEXT[:24], "three 8-character pieces arrived before the error: keep them."
    assert e.value.message == "stream interrupted", "StreamInterrupted must carry the error message from the error event."


def test_a_stream_without_message_stop_is_interrupted():
    events = [e for e in events_for(ok(TEXT)) if e[0] != "message_stop"]
    with pytest.raises(StreamInterrupted) as e:
        collect_stream(events)
    assert e.value.partial_text == TEXT and "message_stop" in e.value.message, "a dropped connection is not a finished reply."


def test_unknown_events_are_ignored_and_it_works_on_an_iterator():
    events = iter([("message_start", {"message": {"usage": {"input_tokens": 3}}}), ("ping", {}),
                   ("content_block_delta", {"delta": {"text": "Hi"}}),
                   ("message_delta", {"delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 1}}), ("message_stop", {})])
    assert collect_stream(events) == {"text": "Hi", "input_tokens": 3, "output_tokens": 1, "stop_reason": "end_turn"}, "Unknown events such as ping must be ignored, and the result must work from a plain iterator."
