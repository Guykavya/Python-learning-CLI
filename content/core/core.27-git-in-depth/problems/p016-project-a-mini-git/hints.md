## Hint 1

Build it in the order of the tests: `commit` and `current` first (an empty repository has an unborn branch: HEAD
names `main`, but `main` is not in `branches` yet), then `branch` and `checkout`, then `log`, then `reset_hard`,
then `merge`. Two small private helpers carry most of the work: one that **moves HEAD's target** (the branch HEAD
names, or HEAD itself when detached) and writes the reflog entry, and one that **resolves** a name (branch or
commit id) to a commit id or raises `ValueError`.

## Hint 2

```
current():  branches.get(head)  if head is a branch,  head if head is a commit id,  else None
_move_head(cid, why):
    if head in branches or head not in commits:  branches[head] = cid      (normal or unborn branch)
    else:                                         head = cid               (detached)
    reflog.append((cid, why))
commit(message, changes):
    parent = current(); files = copy of parent's files (or {}) updated with changes
    make "c<next number>" with parents [parent] (or []), then _move_head(id, "commit: " + message)
merge(name):
    theirs in ancestors(ours)  -> "Already up to date."
    ours in ancestors(theirs)  -> _move_head(theirs, ...); "Fast-forward"
    base = merge_bases(graph, ours, theirs)[0]
    for each path in sorted(union of the three file dicts): three_way_merge on splitlines()
    any conflict -> return the CONFLICT message BEFORE making anything
    else make the commit with parents [ours, theirs], _move_head(...)
```
