## Hint 1

What would a person need to see to decide "yes" or "no" about an overwrite? The size alone (28 -> 8 characters) tells them something is lost; the first changed line tells them **what**. Why must the preview be computed again each time instead of once when the model asks?

## Hint 2

```text
target = sandbox.resolve(params.path); rel = sandbox.rel(target)
folder -> "cannot write: ..."; missing -> "... (new file)"
old = target.read_text(...)
same -> "...; no change)"
for i in range(max(len(old_lines), len(new_lines))):
    a = old_lines[i] or None; b = new_lines[i] or None
    if a != b: return head + f"first change at line {i+1}: {show(a)} -> {show(b)})"
```
