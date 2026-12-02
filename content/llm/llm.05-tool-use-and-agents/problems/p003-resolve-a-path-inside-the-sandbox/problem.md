# Resolve a path inside the sandbox

Chapter section 2.1. Every path the model sends is **untrusted input**. Write the heart of the sandbox: `Sandbox(root).resolve(rel)`, which turns a root-relative path from the model into a **real path inside the root**, or raises `PathEscape`.

The starter gives you the class, `self.root` (already resolved to an absolute path) and the two exception classes (`PathEscape` is a `SandboxError`). Write `resolve` so that it:

1. refuses anything that is not a `str`, and any string containing a null byte `"\x00"`;
2. refuses **absolute** paths, for every operating system: starting with `/` or `\` (this covers Windows `\\server\share` network paths), or with a drive letter (`C:\x`, and also `C:x`, where the second character is `:`);
3. treats `\` as a folder separator (replace it with `/`), because on Windows `notes\..\..\x` climbs out of the root: your check must not depend on the operating system the code runs on;
4. **resolves** the joined path (`Path.resolve()` normalises `.` and `..` and follows symlinks) and refuses it unless it ends up **inside** the root (`relative_to` raises `ValueError` otherwise);
5. refuses the trash folder `.trash` and anything inside it, however it is reached (`inbox/../.trash/x`);
6. returns the resolved `Path` otherwise. Paths that do not exist yet are fine (a file about to be written).

Error messages go back to the model, so they say **why** in a few words and quote the path the model sent, but they **never** contain the absolute root path (the real location of the folder on disk is none of the model's business).

## Example

```python
sb = Sandbox(tmp_path / "ws")                      # contains inbox/, notes/ ...
sb.resolve("notes/ideas.txt")          # -> sb.root / "notes" / "ideas.txt"
sb.resolve("inbox/../notes/diary.txt") # -> sb.root / "notes" / "diary.txt"   ('..' is fine if you stay inside)
sb.resolve("notes/../../secret.txt")   # PathEscape: path 'notes/../../secret.txt' is outside the allowed folder
sb.resolve("C:x")                      # PathEscape: absolute paths are not allowed: 'C:x'
sb.resolve(".trash/manifest.jsonl")    # PathEscape: the trash folder is not accessible
```

The tests build the chapter's practice folder with `make_workspace(root)` (inbox/, notes/, and a secret file **next to** the root, outside it). The symlink test is skipped on systems that cannot create symlinks.
