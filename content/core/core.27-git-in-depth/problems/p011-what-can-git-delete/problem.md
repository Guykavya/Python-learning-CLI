# What can git delete?

`git gc` may delete a commit only when **nothing** leads to it any more: no ref (branch, tag, HEAD, remote-tracking
branch) and no **reflog** entry reaches it through parent arrows (chapter sections 7.2, 7.4 and 7.5). A deleted
branch's commits are therefore safe as long as the reflog still names them.

Write `unreachable(graph, refs, reflog)` that returns the commits garbage collection may delete, as a **sorted
list** (`sorted()` of the ids).

- `graph` is a dict `{commit_id: [parent_ids]}`, first parent first.
- `refs` is a dict `{name: commit_id}`, for example `{"main": "C", "v1.0": "B", "HEAD": "C"}`. Every value is a
  commit id.
- `reflog` is a list of commit ids: the positions the reflog still remembers.
- A commit is kept when it is an ancestor (itself included) of any ref value or any reflog entry. Every other
  commit of `graph` is in the answer.

**Example** (chapter section 7.5)

```python
graph = {"one": [], "two": ["one"], "three": ["two"],
         "idea": ["three"], "bolder": ["idea"],      # a deleted branch
         "old": ["two"]}                              # left behind by a reset, long ago
unreachable(graph, {"main": "three"}, ["three", "bolder", "idea"])    # ["old"]
unreachable(graph, {"main": "three"}, [])                             # ["bolder", "idea", "old"]
```
