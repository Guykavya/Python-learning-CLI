# Parse a version

Python tools must sort versions (chapter section 2). Write `parse_version(text)`. It returns a **key**: any value
that Python can compare with `<`, `==` and `sorted(..., key=parse_version)`, so that the keys sort the way PEP 440
sorts versions. The exact shape of the key is yours; the tests only compare keys with each other.

**The grammar** (after `text.strip()` and lower-casing the text):

```text
[v] N(.N)* [pre] [.postN] [.devN]
pre = a, b or rc, then a number N; a separator "-", "_" or "." may stand before the letter and after it
```

- `N` is one or more digits: `1`, `0`, `10`, `002`. A release has one or more numbers separated by dots.
- The letters and numbers must appear **in this order**: release, pre-release, post-release, dev release.
- The text must match the whole grammar. Anything else (`banana`, `1.0..1`, `1.`, `1.0rc`, an empty text,
  `1.0.dev1.post1`) raises `ValueError` with the text in the message.

**The ordering** you must produce:

- The release numbers compare as numbers: `1.10 > 1.2`.
- **Trailing zeros are ignored**: `1.0 == 1.0.0 == 1.0.0.0`, and `1 == 1.0`.
- For the same release: `dev only < a < b < rc < final < post`, and inside a letter the number decides
  (`1.0a2 < 1.0a10`). `X.devN` (a dev release of the final) sorts **before** `X.a1`.
- A `.devN` always sorts before the same version without it (`1.0rc1.dev1 < 1.0rc1`, and `1.0.post1.dev1 < 1.0.post1`).
- Spelling variants are the same version: `1.0-rc.1 == 1.0rc1`, `v1.2 == 1.2`, `1.0RC1 == 1.0rc1`, `01.002 == 1.2`.

Epochs (`2!1.0`) and local labels (`1.0+ubuntu1`) are **not** part of this problem: they raise `ValueError`.

**Example**

```python
sorted(["1.0.post1", "1.0", "1.0rc1", "1.0a1", "1.0.dev3", "1.10", "1.2"], key=parse_version)
# ['1.0.dev3', '1.0a1', '1.0rc1', '1.0', '1.0.post1', '1.2', '1.10']
parse_version("1.0") == parse_version("1.0.0")      # True
```
