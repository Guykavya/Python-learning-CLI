## Hint 1

Which index is the first "recent" message? (`len(messages) - keep`.) How do you change one key of a dict **without** changing the original? Why does `m["content"] = ...` inside the loop change the caller's transcript?

## Hint 2

```text
cut = len(messages) - keep
out = []
for i, m in enumerate(messages):
    if 0 < i < cut and m["role"] == "tool" and len(m["content"]) > max_old_chars:
        m = {**m, "content": m["content"][:max_old_chars] + "... [older result shortened from N characters]"}
    out.append(m)
return out
```
