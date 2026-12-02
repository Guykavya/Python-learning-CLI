# Hash a data file

Chapter section 2.1. A run record stores a **fingerprint of the data**: if one byte of the file changes, the fingerprint changes.
Write `file_sha256(path, n=16, chunk_size=1 << 20)`:

- open the file in **binary** mode and feed it to `hashlib.sha256` in chunks of `chunk_size` bytes (a 40 GB file must not be loaded
  into memory at once);
- return the **first `n` hexadecimal characters** of the digest (`n=64` gives the whole digest);
- `path` may be a `str` or a `pathlib.Path`.

The tests check: the digest equals `hashlib.sha256(all_bytes).hexdigest()[:n]` on a 3 MB file and at awkward chunk sizes; a file with
`\n` line ends and the same text with `\r\n` give **different** hashes; the memory used while hashing a 6 MB file stays well below 6 MB.

## Example

```python
>>> pathlib.Path("tiny.csv").write_bytes(b"a,b\n1,2\n")
>>> file_sha256("tiny.csv")
'492d5ea496056f1a'
>>> file_sha256("tiny.csv", n=8)
'492d5ea4'
```
