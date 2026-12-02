## Approach

A hash object is built up with `update()`, so the file can be fed in pieces of `chunk_size` bytes. `iter(callable, sentinel)` calls
`f.read(chunk_size)` again and again until it returns the sentinel `b""`, which marks the end of the file. The file is opened in
binary mode, so no newline translation happens: a file with CRLF line ends really is a different file.

## Code

```python
import hashlib

def file_sha256(path, n=16, chunk_size=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()[:n]
```

## Complexity

Time `O(size)`. Memory `O(chunk_size)`, independent of the file size.

## Another way

A `while True` loop with an explicit `chunk = f.read(chunk_size)`; `if not chunk: break`. On Python 3.11 and later,
`hashlib.file_digest(f, "sha256")` does the same in one call; here we write the loop so you see how it works.
