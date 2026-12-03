# Project: a mini Git

Build the class `MiniGit` of chapter section 12: git's everyday moves on an in-memory graph. Each commit stores a
full **snapshot** of the files (a dict `{file name: text}`), like git's tree. You may copy `ancestors`,
`merge_bases` and `three_way_merge` (with `changes` and `apply`) from the chapter or from problems p001, p002 and
p006 into your solution.

## State (attributes the tests read)

| Attribute | Meaning |
|---|---|
| `commits` | dict `{id: {"parents": [...], "files": {...}, "message": str}}` |
| `branches` | dict `{branch name: commit id}` |
| `head` | the name of the current branch, or a **commit id** when HEAD is detached |
| `reflog` | list of `(commit id, text)` tuples, **newest last** |

A new `MiniGit()` has no commits, no branches, `head == "main"` and an empty reflog. Commit ids are `"c1"`, `"c2"`,
`"c3"`, ... in **creation order**, counting every commit the repository makes (normal and merge commits).

## Methods

Each item gives what the method does and the reflog entry it adds.

- `current()`: the commit id HEAD resolves to (through the branch, or the id itself when detached); `None` in an
  empty repository. No reflog entry.
- `graph()`: a **new** dict `{id: list of parent ids}`. No reflog entry.
- `commit(message, changes)`: a new commit whose parent is `current()` (no parent for the first commit); its files
  are the parent's files updated with the dict `changes`. Moves the branch HEAD names (or HEAD itself when
  detached) and returns the new id. Reflog: `(id, "commit: <message>")`.
- `branch(name)`: creates a branch at `current()`; HEAD does not move. No reflog entry.
- `checkout(name)`: if `name` is a branch, `head = name`; if it is a commit id, HEAD is detached: `head = name`.
  Reflog: `(current() after the move, "checkout: moving to <name>")`.
- `merge(name)`: merges the branch `name` into the current one; see below.
- `reset_hard(target)`: `target` is a branch name or a commit id; moves the branch HEAD names (or HEAD when
  detached) to that commit. Reflog: `(id, "reset: moving to <id>")`.
- `log()`: `["<id> <message>", ...]` for every commit reachable from HEAD, **newest first** (by the number in the
  id); `[]` in an empty repository. No reflog entry.

## Merge

Let `ours = current()` and `theirs = branches[name]`. Check in this order:

1. `theirs` is an ancestor of `ours` (including equal): return `"Already up to date."`. Nothing changes, no reflog
   entry.
2. `ours` is an ancestor of `theirs`: **fast-forward**. Move the current branch to `theirs`, add
   `(theirs, "merge <name>: Fast-forward")` to the reflog, return `"Fast-forward"`. No commit is made.
3. Otherwise a **three-way merge**. The base is a merge base of the two (if there are several, any one). For every
   file name in the base, ours or theirs, sorted: merge the three texts **line by line** with `three_way_merge`
   (`text.splitlines()`; a missing file counts as `""`), and join the merged lines with `"\n"`.
   - If no file conflicts: make a commit with parents `[ours, theirs]` (ours **first**), the merged files and the
     message `"Merge branch '<name>'"`; move the current branch to it; add
     `(id, "merge <name>: Merge made by three-way merge")`; return `"Merge made by three-way merge"`.
   - If one or more files conflict: return `"CONFLICT in <names>: fix them, then commit"`, where `<names>` are the
     conflicting file names, sorted, joined by `", "`. **Make no commit, move nothing, add no reflog entry**: the
     repository is exactly as before.

## Errors

Raise `ValueError` for: `branch()` in an empty repository or with a name that already exists; `checkout()` or
`reset_hard()` with a name that is neither a branch nor a commit id; `merge()` with a name that is not a branch.

## Example (the start of the chapter's story)

```python
repo = MiniGit()
repo.commit("A: start", {"app.txt": "line A"})                   # "c1"
repo.commit("B: menu", {"app.txt": "line A\nline B"})            # "c2"
repo.branch("topic")
repo.checkout("topic")
repo.commit("E: topic work", {"topic.txt": "topic 1"})           # "c3"
repo.checkout("main")
repo.commit("F: fix on main", {"app.txt": "line A\nline B\nline F"})   # "c4"
repo.merge("topic")      # "Merge made by three-way merge"
repo.graph()             # {"c1": [], "c2": ["c1"], "c3": ["c2"], "c4": ["c2"], "c5": ["c4", "c3"]}
repo.log()[0]            # "c5 Merge branch 'topic'"
```

Before you code each step, hand-trace it: draw the graph, move the pointers, then compare with the tests.
