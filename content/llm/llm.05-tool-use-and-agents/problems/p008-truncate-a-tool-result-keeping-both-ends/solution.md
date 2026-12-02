## Approach

A small **fixed-point** computation: the marker's size depends on the count it reports. Starting from `cut = len(text) - limit` (too small, it ignores the marker), each round gives a better count; the count only grows, and its number of digits can change at most once or twice, so a few rounds are enough. The final count is computed from the real head and tail, so it is exact even at a digit boundary (where the result may come out one character short of the limit: still within it).

## Code

```python
def _marker(cut):
    return f"\n[... {cut} characters omitted ...]\n"


def truncate(text, limit=2000):
    if len(text) <= limit:
        return text
    cut = len(text) - limit
    for _ in range(5):
        keep = limit - len(_marker(cut))
        new_cut = len(text) - keep
        if new_cut == cut:
            break
        cut = new_cut
    keep = limit - len(_marker(cut))
    if keep < 2:
        return text[:limit]
    head, tail = (keep + 1) // 2, keep // 2
    return text[:head] + _marker(len(text) - head - tail) + text[len(text) - tail:]
```

## Cost

`O(limit)` to build the result; the loop runs at most a few times.

## Another way

Reserve the room for the longest possible marker (the one that names `len(text)`, which is what the chapter's `truncate` does): `keep = limit - len(marker(len(text)))`. Simpler, may waste a character or two, and still never exceeds the limit. For line-based results (listings, logs), cutting at line boundaries reads better: keep the first and last N **lines**.
