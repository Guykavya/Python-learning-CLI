## Approach

The risk and the preview are **functions of the state**, so they are computed when needed, from the disk, never stored. Going through `sandbox.resolve` gives three things at once: escapes are refused, the path shown is the real one (`notes/ideas.txt`, not `inbox/../notes/./ideas.txt`), and the file read is the one that would be overwritten.

## Code

```python
def write_risk(sandbox, params):
    return "destructive" if sandbox.resolve(params.path).exists() else "write"


def _show(line):
    return "(end of file)" if line is None else repr(line[:40])


def write_preview(sandbox, params):
    target = sandbox.resolve(params.path)
    rel, new = sandbox.rel(target), params.content
    if target.is_dir():
        return f"cannot write: {rel} is a folder"
    if not target.is_file():
        return f"write {len(new)} characters to {rel} (new file)"
    old = target.read_text(encoding="utf-8", errors="replace")
    head = f"write {len(new)} characters to {rel} (OVERWRITES {len(old)} characters; "
    if old == new:
        return head + "no change)"
    old_lines, new_lines = old.splitlines(), new.splitlines()
    for i in range(max(len(old_lines), len(new_lines))):
        a = old_lines[i] if i < len(old_lines) else None
        b = new_lines[i] if i < len(new_lines) else None
        if a != b:
            return head + f"first change at line {i + 1}: {_show(a)} -> {_show(b)})"
    return head + "only line endings change)"
```

## Cost

`O(size of the old file + size of the new content)`.

## Another way

`difflib.unified_diff(old_lines, new_lines, lineterm="")` gives a full diff; show its first few lines (and the count of changed lines) for a richer approval screen. Keep a size cap: a preview is read by a person in a few seconds.
