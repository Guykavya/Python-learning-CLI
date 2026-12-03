# Can it fast-forward?

You are on branch `current` and run `git merge other`. Git can simply **move the `current` pointer forward** to
`other`, without a merge commit, exactly when `current` is an **ancestor** of `other` (chapter section 3.3):
everything `current` has, `other` has too.

Write `is_fast_forward(graph, current, other)` that returns `True` when merging `other` into `current` is a
fast-forward, and `False` otherwise.

- The graph is a dict `{commit_id: [parent_ids]}`; `current` and `other` are commit ids.
- A commit is its own ancestor, so `is_fast_forward(graph, X, X)` is `True` (the pointer "moves" zero steps; git
  says `Already up to date.`).
- If `other` is **behind** `current` (an ancestor of it), the answer is `False`: there is nothing to move forward to.
- Two branches that have **diverged** cannot fast-forward: `False`.

**Example**

```python
#   A <- B <- C <- D      (feature)
#         \
#          `- E           (main moved on)
graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}
is_fast_forward(graph, "B", "D")    # True:  B is an ancestor of D
is_fast_forward(graph, "D", "B")    # False: D is ahead of B
is_fast_forward(graph, "E", "D")    # False: diverged
```
