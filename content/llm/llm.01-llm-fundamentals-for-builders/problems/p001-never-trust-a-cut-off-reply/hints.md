## Hint 1

Which attribute of the reply tells you whether it finished? What should happen to the text when it did not?

## Hint 2

```text
reply = llm.complete(messages, max_tokens=max_tokens)
if reply.stop_reason != "end_turn": raise Truncated(f"... max_tokens={max_tokens}")
return reply.text
```
