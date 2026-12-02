## Hint 1

Check first, build second. Which checks can fail? (the cap, the list, each role). For the roles: what role is expected at index 0, 1, 2, …? `isinstance(True, int)` is `True` in Python: is `True` a sensible `max_tokens`?

## Hint 2

```text
if max_tokens is not a positive int: raise ValueError
for i, m in enumerate(messages): expected = "user" if i even else "assistant"; if m["role"] != expected: raise ValueError(f"message {i}: ...")
body = {model, max_tokens, temperature, messages: [dict(m) for m in messages]};  add system / stream only when used
```
