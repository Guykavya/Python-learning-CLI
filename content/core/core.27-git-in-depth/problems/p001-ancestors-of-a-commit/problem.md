# Ancestors of a commit

In this module a commit graph is a dictionary: each commit id maps to the **list of its parents**, first parent
first (chapter section 1.5). A root commit has `[]`, a normal commit one parent, a merge commit two.

The **ancestors** of a commit are all the commits you reach by following parent arrows, as far as they go. As in
the chapter (section 3.1), a commit counts as one of its **own** ancestors.

Write `ancestors(graph, tip)` that returns the **set** of ancestors of `tip`, `tip` included.

- Follow **every** parent of a merge commit, not only the first.
- Two paths can lead to the same commit (a merge joins two lines that share history). Visit each commit only
  once: a history with many merges must still be fast.
- Do not change `graph`.

**Example**

```python
graph = {
    "A": [], "B": ["A"], "C": ["B"],
    "D": ["B"],           # a second line of work, also from B
    "M": ["C", "D"],      # merge commit: first parent C, second parent D
}
ancestors(graph, "C")     # {"A", "B", "C"}
ancestors(graph, "M")     # {"A", "B", "C", "D", "M"}
ancestors(graph, "A")     # {"A"}
```
