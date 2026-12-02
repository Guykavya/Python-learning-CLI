# Ask the small model first

Chapter section 6.2. If a cheap model is right most of the time **and you can tell when it is not**, use it first and **escalate** only the hard requests to the big model. The saving depends on how often you escalate.

Write `route(question, small, large, validate, price_small, price_large, max_tokens=100)` (and `call_cost` of p014, which you need) returning a dict:

1. call `small.complete([{"role": "user", "content": question}], max_tokens=max_tokens)` once;
2. the small reply is **acceptable** when it ended normally (`stop_reason == "end_turn"`) **and** `validate(reply)` returns `None` (`validate` returns `None` for a good reply or a short text naming the problem, as in p018);
3. if it is acceptable, the **large model is never called**;
4. otherwise call `large` once with the same message and the same cap, and use its reply;
5. return `{"text": ..., "model": "small" or "large", "cost": ..., "escalated": bool, "valid": bool}` where `cost` is the dollar cost of **every call that was made** (computed from each reply's `usage` and the matching price with `call_cost`, no cached tokens), and `valid` says whether the **final** reply is acceptable (so a large reply that still fails validation gives `valid = False`).

`small` and `large` are `FakeLLM`s; the prices are illustrative placeholders passed in by the caller.

The tests call your function with a **`FakeLLM`**: a scripted stand-in for a provider client (chapter section 1.3, no network, no key, no real model output).
`llm.complete(messages, *, system=None, max_tokens=256, temperature=1.0)` returns a `Reply(text, usage, stop_reason, latency_s)`; `usage` is `Usage(input_tokens, output_tokens)`;
`stop_reason` is `"end_turn"` or `"max_tokens"` (the text is cut to `max_tokens * 4` characters); `llm.calls` lists the replies so far. Tokens are estimated as `ceil(len(text) / 4)` plus 4 per message.
Your function receives `llm` as an argument and never imports the fake. All prices and speeds in these problems are **illustrative numbers, not any provider's real ones**.
