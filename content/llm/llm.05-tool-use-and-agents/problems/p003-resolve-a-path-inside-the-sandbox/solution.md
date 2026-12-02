## Approach

Check what is wrong with the **string** first (type, null byte, absolute forms for every OS), then normalise the **path** and check where it **ends up**. `Path.resolve()` does the normalisation and also follows symlinks, so a link inside the folder that points outside is caught by the same `relative_to` test. Replacing `\` with `/` first makes the result the same on Linux, macOS and Windows; relying on the OS would let `notes\..\..\x` through on Linux tests and then fail on Windows.

## Code

```python
def resolve(self, rel):
    if not isinstance(rel, str) or "\x00" in rel:
        raise PathEscape("invalid path")
    if rel.startswith(("/", "\\")) or (len(rel) > 1 and rel[1] == ":"):
        raise PathEscape(f"absolute paths are not allowed: {rel!r}")
    clean = rel.replace("\\", "/")
    target = (self.root / clean).resolve()
    try:
        inner = target.relative_to(self.root)
    except ValueError:
        raise PathEscape(f"path {rel!r} is outside the allowed folder") from None
    if inner.parts and inner.parts[0] == TRASH:
        raise PathEscape("the trash folder is not accessible")
    return target
```

## Cost

`O(length of the path)` plus one `resolve` (a few system calls to follow symlinks).

## Another way

Python 3.9+ has `target.is_relative_to(self.root)`, which returns a bool instead of raising. Some systems go further and open files relative to a directory handle (`openat` with `O_NOFOLLOW`) so that a symlink created **between** the check and the use cannot win the race; for an agent working on your own folder, resolve-then-check is the usual level.
