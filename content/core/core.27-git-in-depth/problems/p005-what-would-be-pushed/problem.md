# What would be pushed?

`git push` sends the commits that your local branch has and the remote branch does not: the range
`origin/main..main` (chapter section 3.2), that is `ancestors(local) - ancestors(remote)`.

Write `commits_to_push(graph, local, remote)` that returns those commits as a **list, newest first**.

- The graph is a dict `{commit_id: [parent_ids]}`, first parent first. **The dict lists the commits in the order
  they were made, oldest first** (Python dicts keep insertion order). "Newest first" means: in the **reverse** of
  the dict's order.
- `local` and `remote` are commit ids. `remote` can be `None`: the branch was never pushed, so every ancestor of
  `local` is sent.
- If `local` has nothing that `remote` lacks (equal, or behind), return `[]`.
- If the two have diverged, still return the local-only commits. (The push itself would be rejected, chapter section
  10.1, but this function only answers "what is mine and not theirs".)

**Example**

```python
#   A <- B <- C <- D      (main, local)
#        ^
#   origin/main (remote) is at B
graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"]}
commits_to_push(graph, "D", "B")      # ["D", "C"]
commits_to_push(graph, "B", "D")      # []   (local is behind)
commits_to_push(graph, "B", None)     # ["B", "A"]
```
