## Approach

A content-addressed store makes the **name a function of the content**. That one rule gives deduplication (same bytes, same name, one
object) and cheap versioning (a new version is a new name; the old one is still there). Splitting the hash into a two-character folder
and the rest keeps any single folder from holding millions of files (git and DVC do the same).

## Code

```python
class ContentStore:
    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, path):
        h = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
        target = self.root / h[:2] / h[2:]
        if not target.exists():
            target.parent.mkdir(exist_ok=True)
            shutil.copy(path, target)
        return h

    def get(self, h, dest):
        source = self.root / h[:2] / h[2:]
        if not source.exists():
            raise KeyError(f"no object {h} in the store")
        shutil.copy(source, dest)
```

## Complexity

`put` reads the file once: `O(size)` time and, in this version, `O(size)` memory (problem 2 shows how to hash in chunks). `get` and
the existence check are `O(1)` lookups plus the copy.

## Another way

Make the objects read-only (`chmod 0o444`) so nothing can corrupt a stored version, and verify the hash again when you `get`. DVC
also uses a link (hard link, symlink or reflink) instead of a copy so a 10 GB file is not duplicated in the workspace.
