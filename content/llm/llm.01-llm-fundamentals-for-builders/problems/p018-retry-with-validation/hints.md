## Hint 1

One loop of `tries` attempts. Inside: call, add the input tokens to the bill, compute the problem (truncation first, then the validator). On success return at once; on failure, **extend the conversation** for the next attempt. Why must the failed reply be part of the next request?

## Hint 2

```text
msgs = list(messages)
for attempt in 1..tries:  reply = llm.complete(msgs, max_tokens);  billed += reply.usage.input_tokens
    problem = "cut off" if stop_reason != "end_turn" else validate(reply);  if problem is None: return reply, attempt, billed
    msgs = msgs + [assistant: reply.text, user: "That was invalid: ..."]
return None, tries, billed
```
