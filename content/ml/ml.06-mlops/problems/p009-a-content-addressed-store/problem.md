# A content-addressed store

Chapter section 3.1. The idea behind DVC in 18 lines: name a file by the **hash of its content**, keep the big files in a store under
those names, and keep only the short hash (the **pointer**) in git. Write the class `ContentStore(root)`:

- `ContentStore(root)` creates the folder `root` (with parents) if it does not exist;
- `put(path)` reads the file's bytes, computes `h = hashlib.sha256(bytes).hexdigest()` (64 hex characters), copies the file to
  `root / h[:2] / h[2:]` **only if that object does not exist yet** (the same content is stored once, whatever its file name), and
  returns `h`;
- `get(h, dest)` copies the stored object to the path `dest`;
- `get` of a hash that is not in the store raises `KeyError` with the hash in the message.

`path` and `dest` may be `str` or `pathlib.Path`.

(DVC itself uses MD5 for its pointers; the next problem does that. Here we keep the chapter's SHA-256.)

## Example

```python
store = ContentStore("store")
h1 = store.put("v1.csv")            # 'd69b3d277a05...' (64 characters)
store.put("copy_of_v1.csv") == h1   # True: same content, same name, stored once
store.get(h1, "restored.csv")       # the bytes of v1.csv are back
```
