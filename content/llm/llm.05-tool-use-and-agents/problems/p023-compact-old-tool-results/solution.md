## Approach

Build a new list; for the few messages that change, build a new dict with `{**m, "content": ...}` (a shallow copy with one key replaced). Messages that do not change can be shared: the function never modifies them. Index 0 (the task) and the last `keep` messages are excluded by the condition `0 < i < cut`.

## Code

```python
def compact(messages, keep, max_old_chars=200):
    cut = len(messages) - keep
    out = []
    for i, m in enumerate(messages):
        if 0 < i < cut and m["role"] == "tool" and len(m["content"]) > max_old_chars:
            m = {**m, "content": m["content"][:max_old_chars] + f"... [older result shortened from {len(m['content'])} characters]"}
        out.append(m)
    return out
```

## Cost

`O(number of messages)` per model call, plus copying the shortened results. In the chapter's measurement (section 6.2: 12 reads of 1,900-character files) keeping 8 recent messages cut the total from about 41,700 to 26,900 tokens, and keeping 3 to 19,100.

## Another way

Replace old results by a **summary** (written by the model or by code: "read notes/big3.txt: 1,900 characters, starts with ...") instead of a prefix, or drop old tool results entirely and rely on notes (section 6.3) for what must be remembered. Every method trades cost against what the model can still see.
