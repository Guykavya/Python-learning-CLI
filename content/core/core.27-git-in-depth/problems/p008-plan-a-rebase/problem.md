# Plan a rebase

`git rebase onto` replays the commits of your branch that `onto` does not have, **oldest first**, on top of
`onto`. A commit whose **change** is already in `onto` (for example because it was cherry-picked there) is
**skipped**. Git recognises "the same change" by its **patch id**, a hash of the change itself (chapter sections 5.2,
5.3 and 8.2).

Write `rebase_plan(graph, patch, branch_tip, onto)` that returns the list of commits to replay.

- `graph` is a dict `{commit_id: [parent_ids]}`, first parent first. `patch` maps **every** commit id to its patch
  id (a string). Two commits with the same patch id carry the same change.
- The candidates are the commits reachable from `branch_tip` but not from `onto` (the range `onto..branch_tip`).
- Order them **oldest first**: walk from `branch_tip` back along **first parents** while you are still inside the
  range, then reverse. (You may assume the branch has no merge commits inside the range, as in the chapter.)
- Skip every candidate whose patch id equals the patch id of **any** commit reachable from `onto`.
- If the branch is already contained in `onto`, the list is empty.

**Example**

```python
#   A <- B <- C <- D      (feature, branch_tip = "D")
#         \
#          `- E           (main, onto = "E")
graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}
patch = {"A": "p-A", "B": "p-B", "C": "p-C", "D": "p-D", "E": "p-E"}
rebase_plan(graph, patch, "D", "E")     # ["C", "D"]
patch["E"] = "p-C"                      # E is a cherry-pick of C
rebase_plan(graph, patch, "D", "E")     # ["D"]
```
