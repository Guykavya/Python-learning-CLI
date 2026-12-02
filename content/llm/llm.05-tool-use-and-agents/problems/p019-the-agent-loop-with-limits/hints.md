## Hint 1

Write it in two functions: `run_agent` (the loop and the guards) and a `handle(call, ...)` that turns **one** call into `(content, is_error)` and may set a stop reason in a small shared `state` dict. Every check in `handle` is "return early with a result". Which guards must run **before** the model is called, and why does that make every limit a real limit?

## Hint 2

```text
messages = [user task]; steps = tokens = errors_in_a_row = 0; started = clock.time()
while no stop:
    check max_steps, deadline, tokens, errors_in_a_row (in that order) -> stop
    try reply = model(messages, visible_specs, SYSTEM_PROMPT) except Exception -> model_failed
    steps += 1; clock.sleep(reply.latency_s); tokens += estimate(messages) + estimate([text, calls])
    append assistant; if no calls -> done
    errors = 0
    for i, c in enumerate(calls):
        content, err = ("ignored: ...", True) if i >= max_calls_per_reply else handle(c)
        errors += err; append tool message; if stop: break
    errors_in_a_row = errors_in_a_row + 1 if errors == len(calls) else 0
```
