## Hint 1

Walk the list from the end. Keep a running total. When the next-older message would push the total above the budget, stop: you keep a block of the newest messages. What must you check **before** the walk (is there room even for the newest message?) and **after** it (what does the first kept message look like)?

## Hint 2

```text
budget = window - max_tokens;  for m in reversed(messages): cost = counter(content) + 4; if total + cost > budget: break; keep it
if nothing kept: raise ContextTooLong;  reverse;  while the first kept message is not a user message: drop it
```
