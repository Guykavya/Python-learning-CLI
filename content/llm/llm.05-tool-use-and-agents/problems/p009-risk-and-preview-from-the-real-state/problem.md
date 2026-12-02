# Risk and preview from the real state

Chapter sections 2.2 and 2.3. The same tool can be harmless or destructive depending on its arguments **and on the folder**: writing a new file loses nothing, overwriting one loses its old content. And what a person approves must be a **preview computed by our code from the real state**, never the model's own description.

Write two functions for the `write_file` tool. `sandbox` is the chapter's `Sandbox` (methods `resolve(rel) -> Path`, which raises `PathEscape` for escapes, and `rel(path) -> str`); `params` is the chapter's `WriteParams` (fields `path` and `content`).

1. `write_risk(sandbox, params)` -> `"destructive"` when something exists at the resolved target, else `"write"`.
2. `write_preview(sandbox, params)` -> one line, where `<rel>` is the **resolved** root-relative path (`sandbox.rel(sandbox.resolve(params.path))`) and `<n>` is `len(params.content)`:
   - target is a folder: `cannot write: <rel> is a folder`
   - no file yet: `write <n> characters to <rel> (new file)`
   - file exists, same text: `write <n> characters to <rel> (OVERWRITES <old> characters; no change)`
   - file exists, different text: `write <n> characters to <rel> (OVERWRITES <old> characters; first change at line <k>: <old line> -> <new line>)`, comparing `old.splitlines()` and `new.splitlines()` index by index; `<k>` counts from 1; each line is shown as `repr(line[:40])`, or `(end of file)` when that side has no line `k`. (If only line endings differ, end with `only line endings change)`.)

Read the old file with `encoding="utf-8", errors="replace"`, **every time** (the tests edit the file between two previews). Neither function may change anything on disk.

## Example

```python
write_preview(sb, WriteParams(path="notes/new.txt", content="hello"))
# 'write 5 characters to notes/new.txt (new file)'
write_preview(sb, WriteParams(path="notes/ideas.txt", content="replaced"))
# "write 8 characters to notes/ideas.txt (OVERWRITES 28 characters; first change at line 1: 'idea: a folder-tidying agent' -> 'replaced')"
write_risk(sb, WriteParams(path="notes/ideas.txt", content="replaced"))      # 'destructive'
```

The tests use the chapter's `make_workspace` (where `notes/ideas.txt` holds `idea: a folder-tidying agent`, 28 characters) and a sha256 snapshot to check that previews change nothing.
