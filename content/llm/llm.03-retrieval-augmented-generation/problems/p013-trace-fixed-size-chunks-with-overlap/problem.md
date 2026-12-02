# Trace fixed-size chunks with overlap

Chapter sections 4.1 and 4.2. This problem is the module's `trace` assessment. The chapter's fixed-size chunker cuts every `size` characters and lets neighbours share `overlap` characters: the next chunk starts `size − overlap` characters after the previous one. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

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


for text, size, overlap in [("abcdefghijklmnopqrstuvwxyz", 10, 3), ("abcdefghijklmnopqrst", 10, 0), ("abc", 10, 3)]:
    chunks = chunk_fixed(text, size, overlap)
    print(len(chunks), "chunks:", chunks)
try:
    chunk_fixed("abc", 3, 3)
except ValueError as e:
    print("error:", e)
```

## Example

`chunk_fixed("abcdef", 4, 1)`: step 3; start 0 → `"abcd"` (0 + 4 < 6, go on); start 3 → `"def"` (3 + 4 ≥ 6, stop): `["abcd", "def"]`.

## After you answer

In the first call, which letters appear in two chunks? Why does the second call not produce a third, empty chunk?
