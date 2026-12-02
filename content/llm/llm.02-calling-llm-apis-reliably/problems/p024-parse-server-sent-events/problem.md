# Parse server-sent events

Chapter sections 5.2 and 5.3. Streaming replies arrive as **server-sent events** (SSE): lines of text such as

```text
event: content_block_delta
data: {"type": "content_block_delta", "delta": {"type": "text_delta", "text": "Hello"}}

```

Write a **generator** `parse_sse(lines)` that yields `(event_name, data_dict)` pairs from an iterable of text lines:

- strip a trailing `"\r\n"` or `"\n"` from each line;
- a line `event: name` sets the event name (strip spaces); a line `data: …` adds its text (after `data:`, left-stripped) to the event's data lines;
- a line starting with `:` is a **comment** (keep-alive): ignore it;
- a **blank line** ends the event: if it has data lines, yield `(name or "message", json.loads("\n".join(data_lines)))`, then start a new event; a blank line with no data yields nothing;
- an event that never gets its blank line (a cut-off stream) is **not** yielded;
- work **lazily**: never read the whole input first (no `list(lines)`): a stream can be long or never end.

The tests talk to a **`FakeProvider`** (chapter section 1.2): a pretend LLM provider behind `httpx.MockTransport`, so real HTTP client code runs with no network. Its scripted steps are `ok(text)`, `status(code, message, retry_after)`, `slow(seconds)`, `hang()` and `garbage()`; time is a `VirtualClock` (`.now`, `.time()`, `.sleep(s)` moves the clock, never really sleeps). It is in the problem's `conftest.py`; your solution receives a `transport`, `client` or `clock` as an argument and never imports it. Scripted replies are written by the course, not real model output.
