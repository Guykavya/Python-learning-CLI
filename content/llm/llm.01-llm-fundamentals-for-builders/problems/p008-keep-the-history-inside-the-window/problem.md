# Keep the history inside the window

Chapter sections 3.1 and 3.3. The context window is a **budget for input plus output**. A chat that re-sends everything eventually fails with `ContextTooLong`. A common fix is to send only the newest messages that fit.

"Fits" has several reasonable meanings; this problem fixes one. Write `fit_history(messages, window, max_tokens, counter=estimate_tokens)` and the exception class `ContextTooLong(Exception)` (define both, and `estimate_tokens(text) = ceil(len(text)/4)`, `0` for empty, in `solution.py`):

- `messages` is a list of `{"role", "content"}` that alternates `user`, `assistant`, …, and **ends with a user message** (otherwise raise `ValueError`); an empty list returns `[]`;
- the **input budget** is `window − max_tokens` (the room that must be left for the reply);
- a message costs `counter(content) + 4`;
- go from the **newest** message backwards, keeping whole messages while the total stays **at most** the budget; stop at the first message that does not fit (the kept messages are always a contiguous suffix);
- if the **newest message alone** does not fit, raise `ContextTooLong` (never silently drop what the user just asked);
- the returned list must **start with a user message**: if the kept suffix starts with an assistant message, drop it;
- return the kept messages in their original order and do not change the list you were given.

## Example

```text
costs (newest last): user 14, assistant 24, user 14, assistant 24, user 14        window 60, max_tokens 10  ->  budget 50
newest 14, +24 = 38, +14 = 52 > 50: stop. Kept [assistant, user]; it starts with an assistant: drop it  ->  [user]
```

The tests call your function with a **`FakeLLM`**: a scripted stand-in for a provider client (chapter section 1.3, no network, no key, no real model output).
`llm.complete(messages, *, system=None, max_tokens=256, temperature=1.0)` returns a `Reply(text, usage, stop_reason, latency_s)`; `usage` is `Usage(input_tokens, output_tokens)`;
`stop_reason` is `"end_turn"` or `"max_tokens"` (the text is cut to `max_tokens * 4` characters); `llm.calls` lists the replies so far. Tokens are estimated as `ceil(len(text) / 4)` plus 4 per message.
Your function receives `llm` as an argument and never imports the fake. All prices and speeds in these problems are **illustrative numbers, not any provider's real ones**.
