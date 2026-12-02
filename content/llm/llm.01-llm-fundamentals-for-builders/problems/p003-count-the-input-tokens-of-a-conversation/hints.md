## Hint 1

Write the total for ONE message first (its tokens plus the framing). Then ask: what changes for the system prompt, and what must happen when it is `None` or `""`?

## Hint 2

```text
total = sum(counter(content) + 4 for each message)
if system: total += counter(system) + 4
```
