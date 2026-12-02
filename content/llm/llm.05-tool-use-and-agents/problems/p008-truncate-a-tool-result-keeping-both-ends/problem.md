# Truncate a tool result, keeping both ends

Chapter sections 2.4 and 6.2. A tool result goes into the transcript and is re-sent to the model on every later step, so one huge file can flood the conversation. Results are **bounded**: keep the beginning and the end (error messages and totals are often at the end) and say how much was cut.

Write `truncate(text, limit=2000)`:

1. `len(text) <= limit`: return `text` unchanged.
2. Otherwise return `head + marker + tail` where the marker is exactly `f"\n[... {cut} characters omitted ...]\n"`, `cut` is the **exact** number of characters removed, and the **whole** result (marker included) is at most `limit` characters. Use the budget: the kept characters are `keep = limit - len(marker)`, with `head` the first `(keep + 1) // 2` characters and `tail` the last `keep // 2`.
3. If `keep` would be less than 2, return `text[:limit]` (no room for a marker).

The catch: the marker's length depends on the number of digits in `cut`, and `cut` depends on the marker's length. Settle it with a short loop (recompute until the number stops changing). The classic mistake is to keep `limit` characters and add the marker *on top*: the result is then **longer** than the limit (4,600 characters would become 2,035 for a limit of 2,000). The chapter avoids it by reserving room for the longest possible marker; here you do it exactly, so the count in the marker is right and the budget is used to the last character.

## Example

```python
truncate("hello", 100)        # 'hello'
out = truncate("A" * 1500 + "-----MIDDLE-----" * 100 + "Z" * 1500, 2000)
len(out)                      # 2000
out[:4], out[-4:]             # ('AAAA', 'ZZZZ')
# the marker line inside out: '[... 2635 characters omitted ...]'
```
