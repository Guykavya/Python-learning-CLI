# The client: one call over HTTP

Chapter sections 1.2 and 3.3. Write the core of the client: **one** call, no retries, every outcome turned into a value or a typed error. `starter.py` gives you the error classes, `classify_status` and the `Completion` record.

`complete(transport, messages, *, api_key="test-key", model="fake-small", system=None, max_tokens=512, temperature=0.0, timeout=10.0, base_url="https://api.fake-llm.test")`:

1. With `httpx.Client(transport=transport, base_url=base_url)`, `POST /v1/messages` with the JSON body `{"model", "max_tokens", "temperature", "messages"}` plus `"system"` when given, the header `x-api-key: api_key`, and `timeout=timeout`.
2. A **successful** status (2xx): read `data = response.json()` and return `Completion(text, input_tokens, output_tokens, stop_reason, model)`: `text` joins the `"text"` of every content block of type `"text"`; the rest comes from `data["usage"]`, `data["stop_reason"]`, `data["model"]`. If the body is not that JSON (not JSON at all, or a key is missing) raise `MalformedResponse`.
3. An **error** status: take the message from `body["error"]["message"]` (or `f"HTTP {status}"` if the body has none), the `retry-after` header as a `float` (or `None`), and **raise** `classify_status(status, message, retry_after)`.
4. `httpx.TimeoutException` → raise `RequestTimeout`; any other `httpx.TransportError` → raise `ServerError`.

The tests talk to a **`FakeProvider`** (chapter section 1.2): a pretend LLM provider behind `httpx.MockTransport`, so real HTTP client code runs with no network. Its scripted steps are `ok(text)`, `status(code, message, retry_after)`, `slow(seconds)`, `hang()` and `garbage()`; time is a `VirtualClock` (`.now`, `.time()`, `.sleep(s)` moves the clock, never really sleeps). It is in the problem's `conftest.py`; your solution receives a `transport`, `client` or `clock` as an argument and never imports it. Scripted replies are written by the course, not real model output.
