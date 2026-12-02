## Hint 1

Why is `rel.startswith("..")` not enough? Try `notes/../../x` (starts innocently) and `inbox/../notes/a.txt` (contains `..` but is harmless). What single question decides both: where does the path **end up**? And what does `Path.resolve()` do with a symlink?

## Hint 2

```text
if rel is not a str or contains "\x00": raise PathEscape("invalid path")
if rel starts with "/" or "\" or rel[1] == ":": raise PathEscape("absolute paths are not allowed: ...")
target = (root / rel.replace("\\", "/")).resolve()
try inner = target.relative_to(root) except ValueError: raise PathEscape("path ... is outside the allowed folder")
if inner.parts and inner.parts[0] == ".trash": raise PathEscape("the trash folder is not accessible")
return target
```
Use `from None` when re-raising inside `except ValueError`, so the message the model sees is only yours.
