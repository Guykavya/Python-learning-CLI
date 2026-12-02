## Approach

The model's `name` is a **request**, so the decision is made from where the name *resolves to*. The text checks (`invalid`, `absolute`) run first because they are about the string itself: `root / "/etc/passwd"` is `/etc/passwd` (joining an absolute path throws the root away), and `C:\...` is only absolute on Windows, so it is refused by its characters to behave the same everywhere. Then `resolve()` does the work no text check can: it applies `..`, follows symbolic links, and gives the real destination, which must be **inside** the resolved root. The remaining checks (extension allow-list, regular file, size cap) keep the tool from reading something it should not even if it is inside the folder.

## Code

```python
def read_attachment(root, name, max_bytes=100_000):
    if not isinstance(name, str) or not name or "\x00" in name:
        raise AttachmentError("invalid")
    rel = name.replace("\\", "/")
    if rel.startswith("/") or (len(rel) > 1 and rel[1] == ":"):
        raise AttachmentError("absolute")
    root = Path(root).resolve()
    target = (root / rel).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        raise AttachmentError("outside") from None
    if target.suffix.lower() not in ALLOWED:
        raise AttachmentError("extension")
    if not target.is_file():
        raise AttachmentError("missing")
    if target.stat().st_size > max_bytes:
        raise AttachmentError("too_big")
    return target.read_text(encoding="utf-8", errors="replace")
```

## Cost

A few system calls (`resolve`, `stat`) and one read of at most `max_bytes`.

## Another way

Open the file with a **file descriptor relative to the root** (`os.open(..., dir_fd=...)` with `O_NOFOLLOW`), so that the check and the open cannot be separated by an attacker who swaps a link in between (a time-of-check/time-of-use race). In a shared service, store attachments under random ids and never let the model name a path at all: it passes an attachment id from a list your code gave it.
