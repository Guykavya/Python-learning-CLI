## Approach

Every change is a **rename**, never a delete, and every rename is checked first so nothing is overwritten. The manifest is an append-only record of what went into the trash and from where; numbering entries by the manifest length gives unique, readable names without the clock (the chapter uses milliseconds, which can collide in a fast loop and are harder to test).

## Code

```python
def move(self, src, dst):
    a, b = self.resolve(src), self.resolve(dst)
    if not a.exists():
        raise SandboxError(f"{src!r} does not exist")
    if b.exists():
        raise SandboxError(f"{dst!r} already exists; refusing to overwrite")
    b.parent.mkdir(parents=True, exist_ok=True)
    os.replace(a, b)

def trash(self, rel):
    p = self.resolve(rel)
    if p == self.root:
        raise SandboxError("cannot trash the root folder")
    if not p.exists():
        raise SandboxError(f"{rel!r} does not exist")
    name = f"{len(self._manifest()) + 1}-{p.name}"
    (self.root / TRASH).mkdir(exist_ok=True)
    os.replace(p, self.root / TRASH / name)
    with (self.root / TRASH / "manifest.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"trash_name": name, "original": self.rel(p)}) + "\n")
    return name
```

`restore` reads the manifest, checks that the kept copy is still there and that the original path is free, then renames back (full code in `reference.py`, which also refuses moving a folder into itself).

## Cost

Each operation is one rename; `trash` and `restore` read the manifest, `O(entries)`.

## Another way

Store each trashed item in its own numbered folder with a small `info.json` next to it (the freedesktop.org trash layout does something similar). Then nothing needs to scan one growing manifest, and restoring is "read one file".
