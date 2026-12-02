# Hashing embedder

Chapter section 5.2. The simplest embedder needs no training: each word is **hashed** into one of `dim` slots. Write `HashingEmbedder(dim=256)` with `embed(texts)` returning a NumPy array of shape `(len(texts), dim)` (the chapter's `tokenize` is given in `starter.py`):

- for each text, count its tokens (`Counter(tokenize(text))`);
- for each word: `h = zlib.crc32(word.encode())`, slot `h % dim`, sign `+1` if bit 16 of `h` is set (`(h >> 16) & 1`), else `−1`; add `sign × (1 + log(count))` to that slot;
- normalise every row to unit length (a text without tokens stays a zero row).

Use **`zlib.crc32`**, never Python's built-in `hash()`: `hash()` of a string changes from one Python process to the next (it is salted by `PYTHONHASHSEED`), so vectors stored today would not match queries embedded tomorrow. A test runs your code in a second process with a different seed and compares.
