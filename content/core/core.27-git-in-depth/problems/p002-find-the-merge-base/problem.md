# Find the merge base

Before a three-way merge, git needs the **merge base** of the two tips: their **nearest common ancestor**
(chapter section 3.4). "Nearest" has a precise meaning:

1. The **common ancestors** are the commits that are ancestors of both `a` and `b` (a commit is its own ancestor).
2. A common ancestor that is an ancestor of **another** common ancestor is not nearest: drop it.
3. What is left are the best common ancestors. Usually there is exactly one.

Write `merge_base(graph, a, b)` that returns **one** best common ancestor of `a` and `b`, as a commit id.

- The graph is a dict `{commit_id: [parent_ids]}`, first parent first.
- If `a` is an ancestor of `b`, the answer is `a` itself (and the other way round).
- After **criss-cross** merges there can be two best common ancestors, neither behind the other. Then return
  **any one** of them: the tests accept each of them (git's `merge-base` also prints just one).
- If the two commits have **no** common ancestor (two unrelated histories), return `None`.

You may copy `ancestors` from problem p001 or chapter section 3.1 into your solution.

**Example**

```python
#   A <- B <- C <- D <- F      (main)
#                    \
#                     `- E      (topic)
graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["D"], "F": ["D"]}
merge_base(graph, "F", "E")    # "D"
merge_base(graph, "B", "E")    # "B"   (B is an ancestor of E)
```
