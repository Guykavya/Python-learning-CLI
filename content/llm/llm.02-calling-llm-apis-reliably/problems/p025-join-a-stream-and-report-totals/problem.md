# Join a stream and report totals

Chapter sections 5.3 and 5.4. A stream is a sequence of events: `message_start` (with the input token count), many `content_block_delta` (each with a piece of text), `message_delta` (the stop reason and the output tokens) and finally `message_stop`. A stream can also **break**: an `error` event, or simply no `message_stop`.

Write `collect_stream(events)` for an iterable of `(event, data)` pairs (as produced by `parse_sse`), returning a dict `{"text", "input_tokens", "output_tokens", "stop_reason"}`, and the exception class `StreamInterrupted(Exception)` with the attributes `message` and `partial_text`:

- `message_start`: `input_tokens = data["message"]["usage"]["input_tokens"]`;
- `content_block_delta`: append `data["delta"]["text"]` to the text;
- `message_delta`: `stop_reason = data["delta"]["stop_reason"]`, `output_tokens = data["usage"]["output_tokens"]`;
- `error`: raise `StreamInterrupted(data["error"]["message"], partial_text=the text so far)`;
- `message_stop`: return the result;
- any other event (such as `ping`): ignore it;
- if the events end without `message_stop`: raise `StreamInterrupted("stream ended before message_stop", partial_text=…)`.

The tests talk to a **`FakeProvider`** (chapter section 1.2): a pretend LLM provider behind `httpx.MockTransport`, so real HTTP client code runs with no network. Its scripted steps are `ok(text)`, `status(code, message, retry_after)`, `slow(seconds)`, `hang()` and `garbage()`; time is a `VirtualClock` (`.now`, `.time()`, `.sleep(s)` moves the clock, never really sleeps). It is in the problem's `conftest.py`; your solution receives a `transport`, `client` or `clock` as an argument and never imports it. Scripted replies are written by the course, not real model output.
