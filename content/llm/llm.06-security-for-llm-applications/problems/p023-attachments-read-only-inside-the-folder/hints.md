## Hint 1

What are you really asking: "does this string look dangerous?" or "where will the operating system end up if I open it?" Which of the escapes in the statement can a text check not see at all (think of a link)?

## Hint 2

Do the cheap text checks first, on a copy where `\` is `/`: null byte, a leading `/`, a `:` in second place. Then ask the file system: `(root / rel).resolve()` follows `..` and symbolic links; `target.relative_to(root.resolve())` raises `ValueError` when the target is outside. Only then look at the suffix, whether it is a file, and its size.

## Hint 3

```text
if name is not a non-empty str without "\x00":      raise invalid
rel = name.replace("\\", "/")
if rel starts with "/" or rel[1] == ":":            raise absolute
root = Path(root).resolve(); target = (root / rel).resolve()
if target is not inside root:                       raise outside      (try: target.relative_to(root) except ValueError)
if target.suffix.lower() not in ALLOWED:            raise extension
if not target.is_file():                            raise missing
if target.stat().st_size > max_bytes:               raise too_big
return target.read_text(encoding="utf-8", errors="replace")
```
