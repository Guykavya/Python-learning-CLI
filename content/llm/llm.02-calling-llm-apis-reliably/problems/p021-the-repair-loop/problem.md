# The repair loop

Chapter sections 4.2 and 4.4. Call the model, check the reply in three layers (parse, schema, grounding), and when it fails **send the problem back** and ask again, a limited number of times. `starter.py` gives you the chapter's schema, system prompt, `build_messages`, `parse_json_lenient`, `validate_invoice`, `check_grounded`, `ParseError`, `ExtractionFailed` and `ExtractionResult`. Write:

`extract(client, document, *, max_repairs=2, max_tokens=400)` returning an `ExtractionResult`:

1. `messages = build_messages(document)`; each attempt calls `client.complete(messages, system=SYSTEM_PROMPT, max_tokens=max_tokens, temperature=0.0)`, which returns an object with `text`, `input_tokens`, `output_tokens`, `stop_reason` and `model`. **Add up the tokens of every attempt.**
2. If `stop_reason == "max_tokens"`, raise `ExtractionFailed(["the reply was cut off at max_tokens"], attempt, input_tokens, output_tokens)` at once: asking again with the same cap would be cut off again.
3. Otherwise `invoice = validate_invoice(parse_json_lenient(text))`; then `check_grounded(invoice, document)`: if it returns problems, treat them as a `ParseError` whose message is the problems joined with `"; "`.
4. Success → `ExtractionResult(invoice, attempt, model, input_tokens, output_tokens, repairs)`.
5. On a `ParseError`: append its message to `repairs`. If this was attempt `max_repairs + 1`, raise `ExtractionFailed(repairs, attempt, input_tokens, output_tokens)`. Otherwise extend the conversation with `{"role": "assistant", "content": text}` and `{"role": "user", "content": f"That reply was rejected: {problem}. Reply again with ONE corrected JSON object only."}` and try again.

The tests talk to a **`FakeProvider`** (chapter section 1.2): a pretend LLM provider behind `httpx.MockTransport`, so real HTTP client code runs with no network. Its scripted steps are `ok(text)`, `status(code, message, retry_after)`, `slow(seconds)`, `hang()` and `garbage()`; time is a `VirtualClock` (`.now`, `.time()`, `.sleep(s)` moves the clock, never really sleeps). It is in the problem's `conftest.py`; your solution receives a `transport`, `client` or `clock` as an argument and never imports it. Scripted replies are written by the course, not real model output.

In the tests `client` is the chapter's `LLMClient` on a `FakeProvider` whose replies are scripted.
