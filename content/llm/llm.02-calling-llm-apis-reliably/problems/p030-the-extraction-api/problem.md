# The extraction API

Chapter section 7 (the module project). This problem is the module's `build` assessment. Build a small web service that turns free-text invoices into validated JSON and **never** returns anything unvalidated. `starter.py` holds the chapter's library (errors, `LLMClient`, `FallbackClient`, `extract`, `TokenBudget`): you write the API on top of it.

`create_app(client, budget=None, today=...)` returns a FastAPI app. `client` is anything with `.complete(...)` (an `LLMClient` or a `FallbackClient`): this is dependency injection, the tests pass one wired to a fake provider. `today` is a function returning the day as a string (default: today's date in ISO format).

- `GET /health` → `{"status": "ok"}`.
- `POST /extract` takes `{"text": ..., "user": ...}` (`text` 1 to 20,000 characters; `user` default `"anonymous"`, at most 64 characters; anything else is a FastAPI `422` before any model call). It returns `request_id` (`"req-0001"`, `"req-0002"`, … per app), `invoice`, `model` (the model that **really** answered), `attempts`, `repairs`, `input_tokens` and `output_tokens`.
- If a `budget` is given: **before** the call, `budget.check(user, day, estimate)` with `estimate = (len(SYSTEM_PROMPT) + len(text)) // 4 + 400`; **after** the call record the real input + output tokens (also when the output was invalid: `ExtractionFailed` carries the tokens). Call `extract(client, text, max_tokens=400)`.

Every outcome is a deliberate status, with `detail = {"request_id", "error", "message"}`:

| situation | status | `error` |
|---|---|---|
| over the token budget | 429 | `budget_exceeded` |
| document too long for the model (`ContextLengthError`) | 413 | `input_too_long` |
| output still invalid after the repairs (`ExtractionFailed`) | 502 | `invalid_model_output` |
| provider unavailable (`AllProvidersFailed`, `RetriesExhausted`) | 503 | `provider_unavailable` |
| deadline exceeded (`DeadlineExceeded`) | 504 | `timeout` |
| our misconfiguration (`AuthError`, `NotFoundError`, `BadRequestError`) | 500 | `misconfigured`, **without** leaking the key or the provider's message |

Keep one log record per request in `app.state.log` (a list of dicts with at least `request_id`, `user` and `status`; add `attempts` for 200 and 502).

The tests talk to a **`FakeProvider`** (chapter section 1.2): a pretend LLM provider behind `httpx.MockTransport`, so real HTTP client code runs with no network. Its scripted steps are `ok(text)`, `status(code, message, retry_after)`, `slow(seconds)`, `hang()` and `garbage()`; time is a `VirtualClock` (`.now`, `.time()`, `.sleep(s)` moves the clock, never really sleeps). It is in the problem's `conftest.py`; your solution receives a `transport`, `client` or `clock` as an argument and never imports it. Scripted replies are written by the course, not real model output.

## What to hand in besides the tests (chapter section 7.4)

Run every failure path through the real service (the chapter's `uvicorn` session), and write a short note for each status code: what the caller should do (retry later, fix the input, contact the operator).
