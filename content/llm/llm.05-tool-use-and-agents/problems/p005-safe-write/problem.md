# Safe write

Chapter sections 2.1 and 6.4. An agent's `write_file` tool must never leave a **half-written file**: if the process dies or the disk fills up in the middle of a write, the old file must still be there, intact. The standard trick is to write a **temporary file in the same folder** and then `os.replace(tmp, target)`, which renames atomically: anyone reading sees the old file or the new one, never half.

The starter gives you `Sandbox(root, max_chars=50_000, writer=default_writer)` with `resolve` from p003. The `writer(path, text)` argument is the function that writes text to a file; it is a parameter so that the tests can make it fail half way. Write `Sandbox.write(rel, content)`:

1. `content` longer than `max_chars` characters: raise `SandboxError` whose message contains `too long` (before touching the disk). Exactly `max_chars` is allowed.
2. Resolve `rel` with `self.resolve` (escapes raise `PathEscape`). If the target is a folder (or the root), raise `SandboxError`.
3. The parent folder must **already exist**: otherwise raise `SandboxError` whose message contains `does not exist`. (Unlike the chapter's version, this write does not create folders; making folders is a separate tool the person can see.)
4. Write with `self.writer(tmp, content)` where `tmp` is a temporary file **in the same folder** as the target (for example `.ideas.txt.tmp`), then `os.replace(tmp, target)`.
5. If anything fails during step 4, **delete the temporary file** (if it exists) and re-raise the original exception unchanged.

## Example

```python
sb = Sandbox(root)
sb.write("notes/new.txt", "hello")          # creates the file; no .tmp file is left
sb.write("notes/ideas.txt", "replaced")      # replaces the file atomically
sb.write("missing/a.txt", "x")               # SandboxError: the folder for 'missing/a.txt' does not exist; create it first
Sandbox(root, writer=half_then_fail).write("notes/ideas.txt", "new")
# OSError: disk full (simulated)  -> notes/ideas.txt still holds its old text, and no temporary file is left
```

The tests use the chapter's `make_workspace(root)` and compare a **snapshot** of the folder (relative path -> sha256 of the bytes) before and after, to prove what changed and what did not.
