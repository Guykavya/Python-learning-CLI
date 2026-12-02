# Move that never overwrites; trash and restore

Chapter sections 2.1 and 4.3. An agent that cannot permanently delete cannot cause permanent loss. Give the sandbox the three "changing" operations, all of them **reversible**:

The starter has `resolve` (p003) and `rel(path)` (a resolved path back to a root-relative string). Write:

1. `list_dir(rel=".")`: sorted names in a folder, folders with a trailing `/` (`"inbox/"`), and **never** the `.trash` folder. Not a folder: `SandboxError`.
2. `move(src, dst)`: both paths through `resolve`. A missing `src` raises `SandboxError` (`... does not exist`); an **existing** `dst` raises `SandboxError` (`... already exists; refusing to overwrite`) **before anything moves**. Missing folders on the way to `dst` are created. (`os.replace` would overwrite silently: check first.)
3. `trash(rel)`: moves the file or folder into the hidden `.trash` folder under a **unique name** and returns that name. Use `f"{n}-{name}"`, where `n` is the number of entries already in the manifest plus one (`1-todo.txt`, `2-todo.txt`, ...), so two files called `todo.txt` from different folders never collide. Append one JSON line `{"trash_name": ..., "original": <root-relative path>}` to `.trash/manifest.jsonl`. Refuse the root itself and a missing path (`SandboxError`).
4. `restore(trash_name)`: finds the entry in the manifest and moves the file back to its original path; returns that path. Raise `SandboxError` when the name is unknown, when it was already restored (no longer in the trash), or when something **already exists** at the original path (`... already exists`): restore never overwrites, and the trashed copy stays restorable.

`.trash` itself is refused by `resolve`, so the model can put things into the trash but never read, change or empty it. Only a person calls `restore`.

## Example

```python
sb.move("inbox/todo.txt", "inbox/recipe-pasta.txt")   # SandboxError: 'inbox/recipe-pasta.txt' already exists; refusing to overwrite
name = sb.trash("inbox/todo (copy).txt")               # '1-todo (copy).txt'
sb.list_dir(".")                                       # ['archive/', 'inbox/', 'notes/']   (no .trash)
sb.restore(name)                                       # 'inbox/todo (copy).txt'  -- the same bytes are back
```

The tests use the chapter's `make_workspace(root)` and sha256 **snapshots** of the folder to prove that a round trip restores identical bytes and that a refused operation changes nothing.
