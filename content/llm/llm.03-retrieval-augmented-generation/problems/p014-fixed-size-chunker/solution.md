## Approach

The simplest chunker: predictable sizes (good for token budgets), blind to meaning (bad for facts). Overlap is the cheap repair: a fact cut at a boundary appears whole in at least one neighbour if it is shorter than the overlap.

## Code

```python
def chunk_fixed(text: str, size: int, overlap: int) -> list[str]:
    """Cut every `size` characters with `overlap` characters shared between neighbours. Blind to sentences."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    step, out, start = size - overlap, [], 0
    while start < len(text):
        out.append(text[start:start + size].strip())
        if start + size >= len(text):
            break
        start += step
    return [c for c in out if c]
```

## Cost

`O(len(text) · size / step)` characters copied.

## Another way

Cut by tokens instead of characters (a chunk of at most 256 tokens), or use the sentence and section chunkers of p015 and p016, which never cut a sentence.
