- **Reading the whole file** with `f.read()` or `path.read_bytes()`: correct digest, but it fails `test_memory_stays_small` and
  would crash on a big file.
- **Text mode** (`open(path)`): Python translates `\r\n` to `\n`, so a CRLF file and an LF file get the same hash. The data really did
  change, and your fingerprint hides it.
- **Dropping the last short chunk** (`while len(chunk) == chunk_size`): the digest is wrong for every file whose size is not an exact
  multiple of the chunk size.
- **Hashing the path** instead of the contents: the digest never changes when the data does.
- **Forgetting `[:n]`**: you return 64 characters when 16 were asked for.
