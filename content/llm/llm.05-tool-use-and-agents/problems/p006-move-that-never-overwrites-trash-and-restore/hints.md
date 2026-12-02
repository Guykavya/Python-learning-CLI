## Hint 1

For each operation, list what could already be at the destination, and decide **before** calling `os.replace`. For the trash names: what happens with `.trash/todo.txt` when you trash `inbox/todo.txt` and later `notes/todo.txt`? Where can you get a number that only ever grows?

## Hint 2

```text
trash(rel):   p = resolve(rel); refuse root / missing
              name = f"{len(manifest rows) + 1}-{p.name}"
              mkdir .trash; os.replace(p, .trash/name); append {"trash_name": name, "original": rel(p)}
restore(n):   row = manifest row with trash_name == n, else SandboxError
              kept = .trash/n must exist (else "already restored")
              dest = resolve(row["original"]); dest exists -> SandboxError("already exists")
              mkdir dest.parent; os.replace(kept, dest); return row["original"]
```
