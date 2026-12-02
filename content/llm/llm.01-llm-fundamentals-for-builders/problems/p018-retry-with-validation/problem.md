# Retry with validation

Chapter section 7.4. Models sometimes return something that is not what you asked for (prose instead of JSON, a missing field). Because checks are cheap and calls are not free, a common pattern is: call, **validate**, and if the check fails, try again **with the problem described**, up to a limit; then give up cleanly.

Write `checked_call(llm, messages, validate, tries=3, max_tokens=100)` returning `(reply or None, attempts, billed_input)`:

- each attempt is `llm.complete(msgs, max_tokens=max_tokens)`; `billed_input` is the sum of `reply.usage.input_tokens` over all attempts made;
- the problem of a reply is: if `stop_reason != "end_turn"`, the text `"the reply was cut off (max_tokens)"` (a truncated reply is invalid whatever `validate` says); otherwise `validate(reply)`, which returns `None` for a good reply or a short text naming the problem;
- on success return `(reply, attempt number, billed_input)`;
- on failure, **append two messages** for the next attempt: the failed reply as `{"role": "assistant", "content": reply.text}` and `{"role": "user", "content": f"That was invalid: {problem}. Reply with valid JSON only."}`; do not change the caller's list;
- after `tries` failures return `(None, tries, billed_input)`.

Each retry **re-sends and re-bills** the growing conversation (chapter section 3): the tests check the billed input.

## Example

```text
replies: "Sure! The total is 42."  then  '{"total": "42"}'  then  '{"total": 42}'
attempts 1 and 2 fail validation; attempt 3 succeeds   ->  (reply, 3, 130)
```

The tests call your function with a **`FakeLLM`**: a scripted stand-in for a provider client (chapter section 1.3, no network, no key, no real model output).
`llm.complete(messages, *, system=None, max_tokens=256, temperature=1.0)` returns a `Reply(text, usage, stop_reason, latency_s)`; `usage` is `Usage(input_tokens, output_tokens)`;
`stop_reason` is `"end_turn"` or `"max_tokens"` (the text is cut to `max_tokens * 4` characters); `llm.calls` lists the replies so far. Tokens are estimated as `ceil(len(text) / 4)` plus 4 per message.
Your function receives `llm` as an argument and never imports the fake. All prices and speeds in these problems are **illustrative numbers, not any provider's real ones**.
