## Hint 1

How does `hashlib.sha256()` let you add data piece by piece? Which method adds a piece, and which one gives the result?

## Hint 2

`f.read(n)` returns at most `n` bytes and returns `b""` at the end of the file. Which loop reads until it gets `b""`? Remember to open
the file in `"rb"` mode.

## Hint 3

```text
h = hashlib.sha256()
open the file in binary mode
repeat: chunk = f.read(chunk_size); stop when chunk is empty; h.update(chunk)
return h.hexdigest()[:n]
```
