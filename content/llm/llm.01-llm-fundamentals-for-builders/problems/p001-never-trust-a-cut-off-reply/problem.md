# Never trust a cut-off reply

Chapter section 1.3. A reply that stopped because it hit `max_tokens` is **not finished**: the text just ends, possibly in the middle of a sentence or a JSON object. The only signal is `stop_reason`. Build the habit: a reply is complete only when `stop_reason == "end_turn"`.

Write `complete_or_raise(llm, messages, max_tokens)` and the exception class `Truncated(Exception)` (define it in `solution.py`):

- make **exactly one** call: `llm.complete(messages, max_tokens=max_tokens)`;
- if `stop_reason == "end_turn"`, return the reply's **text**;
- if `stop_reason == "max_tokens"`, raise `Truncated` with a message that contains the cap (for example `"reply cut off at max_tokens=5"`);
- any other exception from the call (for example `ContextTooLong`) is not yours to catch: let it pass.

## Example

```text
reply "A token is a small piece of text." with max_tokens=100  -> returns the text
reply of 400 characters with max_tokens=5                       -> raises Truncated("reply cut off at max_tokens=5")
```

The tests call your function with a **`FakeLLM`**: a scripted stand-in for a provider client (chapter section 1.3, no network, no key, no real model output).
`llm.complete(messages, *, system=None, max_tokens=256, temperature=1.0)` returns a `Reply(text, usage, stop_reason, latency_s)`; `usage` is `Usage(input_tokens, output_tokens)`;
`stop_reason` is `"end_turn"` or `"max_tokens"` (the text is cut to `max_tokens * 4` characters); `llm.calls` lists the replies so far. Tokens are estimated as `ceil(len(text) / 4)` plus 4 per message.
Your function receives `llm` as an argument and never imports the fake. All prices and speeds in these problems are **illustrative numbers, not any provider's real ones**.
