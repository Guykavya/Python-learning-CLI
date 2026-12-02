def write_risk(sandbox, params):
    """'destructive' when something already exists at the target (overwriting loses it), else 'write'."""
    return "destructive" if sandbox.resolve(params.path).exists() else "write"


def _show(line):
    return "(end of file)" if line is None else repr(line[:40])


def write_preview(sandbox, params):
    """What WOULD happen, computed by our code from the real arguments and the file as it is NOW."""
    target = sandbox.resolve(params.path)
    rel = sandbox.rel(target)
    new = params.content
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
