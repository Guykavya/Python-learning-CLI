- **Hashing the file name or the path**: two copies of the same data get different names, and edited data keeps its name.
- **Copying without the `exists` check**: correct result, but every `put` rewrites the object (slow for big files) and a half-written
  copy can replace a good one.
- **Forgetting `target.parent.mkdir`**: `FileNotFoundError` on the first object of each sub-folder.
- **Returning only `h[:2]` or `h[2:]`**: the pointer must be the full hash; the two parts are only the storage layout.
- **`get` of an unknown hash raising `FileNotFoundError`**: the statement asks for `KeyError` with the hash, which tells the caller
  which object is missing.
- **Storing a path in the store folder** (`root / name`): that is a normal folder, not a content-addressed store.
