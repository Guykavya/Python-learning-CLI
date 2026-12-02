## Approach

Do every cheap check first (size, path, folder), so a refused request changes nothing. Then the two-step write: the temporary file lives next to the target (same folder, so the same file system, which is what makes the rename atomic), and the cleanup in `except` guarantees no debris when the writer fails. A bare `raise` re-raises the original exception, so the caller still learns what went wrong.

## Code

```python
def write(self, rel, content):
    if not isinstance(content, str):
        raise SandboxError("content must be text")
    if len(content) > self.max_chars:
        raise SandboxError(f"content too long ({len(content)} characters; limit {self.max_chars})")
    target = self.resolve(rel)
    if target == self.root or target.is_dir():
        raise SandboxError(f"{rel!r} is a folder")
    if not target.parent.is_dir():
        raise SandboxError(f"the folder for {rel!r} does not exist; create it first")
    tmp = target.with_name(f".{target.name}.tmp")
    try:
        self.writer(tmp, content)
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
```

## Cost

One extra rename per write; the size check is `O(1)`.

## Another way

`tempfile.NamedTemporaryFile(dir=target.parent, delete=False)` creates a temporary file with a random name (safer when two writers might write the same file at once). A fully durable write also calls `os.fsync` on the file before the rename, so the new bytes are on disk before the name points at them.
