# What a long chat really costs

Chapter section 3.2. The API is stateless: to continue a chat you re-send the **whole history** with every call. Call `n` carries `n` user messages and `n − 1` earlier replies, so the input of one call grows linearly with `n` and the **total billed** over `n` turns grows with `n²`.

Write `billed_input(turns, user_tokens, reply_tokens)`: the **total input tokens billed over a chat of `turns` turns** that sends the full history each time. `user_tokens` and `reply_tokens` are the content tokens of one user message and one reply; every message also costs **4 framing tokens** (as in p003). Use integer arithmetic and a **closed form** (no loop over the turns):

- with `u = user_tokens + 4` and `a = reply_tokens + 4`: total = `u · n(n+1)/2 + a · n(n−1)/2`;
- `turns = 0` gives `0`; a negative number of turns or negative token counts raises `ValueError`.

## Example

```text
billed_input(3, 60, 150)   # u = 64, a = 154
call 1: 64    call 2: 64 + 154 + 64 = 282    call 3: 64 + 154 + 64 + 154 + 64 = 500    total 846
```

The tests call your function with a **`FakeLLM`**: a scripted stand-in for a provider client (chapter section 1.3, no network, no key, no real model output).
`llm.complete(messages, *, system=None, max_tokens=256, temperature=1.0)` returns a `Reply(text, usage, stop_reason, latency_s)`; `usage` is `Usage(input_tokens, output_tokens)`;
`stop_reason` is `"end_turn"` or `"max_tokens"` (the text is cut to `max_tokens * 4` characters); `llm.calls` lists the replies so far. Tokens are estimated as `ceil(len(text) / 4)` plus 4 per message.
Your function receives `llm` as an argument and never imports the fake. All prices and speeds in these problems are **illustrative numbers, not any provider's real ones**.
