## Hint 1

Which checks can run without touching the disk at all, and why should they come first? If the writer dies after writing half the text into `tmp`, what is on disk, and what must you do before letting the exception continue?

## Hint 2

```text
if len(content) > max_chars: raise SandboxError("content too long ...")
target = resolve(rel); if target is root or a folder: raise SandboxError
if not target.parent.is_dir(): raise SandboxError("... does not exist ...")
tmp = target.with_name("." + target.name + ".tmp")
try: writer(tmp, content); os.replace(tmp, target)
except BaseException: tmp.unlink(missing_ok=True); raise
```
