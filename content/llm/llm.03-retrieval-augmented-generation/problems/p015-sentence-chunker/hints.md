## Hint 1

Keep a list `current`. The decision is made **before** adding each sentence: would the joined text be too long? Only close a chunk when `current` is not empty, so that a very long sentence still gets added (to an empty group).

## Hint 2

```text
for s in sentences: if current and len(" ".join(current + [s])) > max_chars: chunks.append(" ".join(current)); current = current[-overlap:] if overlap else []
                    current.append(s)
if current: chunks.append(" ".join(current))
```
