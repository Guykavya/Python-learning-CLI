import inspect
import itertools

import httpx

from conftest import FakeProvider, ok
from solution import parse_sse


def test_a_simple_event():
    lines = ["event: ping\n", 'data: {"n": 1}\n', "\n"]
    assert list(parse_sse(lines)) == [("ping", {"n": 1})], "A block of event, data and a blank line must give one (event name, parsed JSON data) tuple."


def test_default_name_comments_and_crlf():
    lines = [": keep-alive\r\n", 'data: {"a": 1}\r\n', "\r\n", "event:  done \n", 'data:{"b": 2}\n', "\n"]
    assert list(parse_sse(lines)) == [("message", {"a": 1}), ("done", {"b": 2})], "no event line means 'message'; comments are skipped; strip \\r\\n."


def test_data_lines_are_joined_with_newlines():
    lines = ["event: big\n", 'data: {"text":\n', 'data: "two lines"}\n', "\n"]
    assert list(parse_sse(lines)) == [("big", {"text": "two lines"})], "several data: lines form one value, joined with '\\n'."


def test_blank_lines_without_data_and_a_cut_off_tail():
    lines = ["\n", "\n", "event: a\n", "\n", 'data: {"x": 1}\n', "\n", "event: last\n", 'data: {"y": 2}\n']
    assert list(parse_sse(lines)) == [("message", {"x": 1})], "an event without data yields nothing; the last event has no blank line: drop it."


def test_it_is_lazy():
    assert inspect.isgeneratorfunction(parse_sse), "write a generator (use yield)."

    def endless():
        for i in itertools.count():
            yield "event: tick\n"
            yield 'data: {"i": %d}\n' % i
            yield "\n"
            if i == 2:
                raise RuntimeError("read past the third event: the parser is not lazy")

    events = parse_sse(endless())
    assert [next(events) for _ in range(3)] == [("tick", {"i": 0}), ("tick", {"i": 1}), ("tick", {"i": 2})], "The parser must yield each event as soon as its blank line arrives, without reading further lines."


def test_a_real_stream_from_the_fake_provider():
    p = FakeProvider([ok("Streaming sends the reply in small pieces.")])
    http = httpx.Client(transport=p.transport(), base_url="https://api.fake-llm.test")
    body = {"model": "fake-small", "max_tokens": 100, "messages": [{"role": "user", "content": "hi"}], "stream": True}
    with http.stream("POST", "/v1/messages", json=body, headers={"x-api-key": "test-key"}) as resp:
        events = list(parse_sse(resp.iter_lines()))
    names = [e for e, _ in events]
    assert names[0] == "message_start" and names[-1] == "message_stop" and names.count("content_block_delta") == 6, "The stream must start with message_start, end with message_stop, and contain every content_block_delta in order (6 of them)."
    assert "".join(d["delta"]["text"] for e, d in events if e == "content_block_delta") == "Streaming sends the reply in small pieces.", "Joining the text of all the deltas must rebuild the whole reply."
