# Run an interactive rebase todo

The todo list of `git rebase -i` is a small program, run from top to bottom (chapter sections 6.1 to 6.3). Write
`run_todo(commits, todo)` that runs one.

**Input**

- `commits` is a dict `{commit_id: (message, change)}`; a change is a short string such as `"+login"`.
- `todo` is a list of tuples, **oldest first**, in one of these forms:

| Tuple | Meaning |
|---|---|
| `("pick", id)` | make a new commit with this commit's message and change |
| `("reword", id, new_message)` | like pick, but with `new_message` as the message |
| `("squash", id)` | melt into the previous new commit: add the change; append the message after `"\n\n"` |
| `("fixup", id)` | like squash, but keep only the previous message |
| `("drop", id)` | leave this commit out |

**Output**: the new commits, oldest first, as a list of pairs `(message, changes)`, where `changes` is the list of
the changes melted into that commit, in order. (A list `[message, changes]` instead of a tuple is accepted too.)

**Errors**: raise `ValueError` for

- a `squash` or `fixup` with no new commit before it (on the first line, or after only `drop` lines);
- an unknown command (such as `"edit"`, which this function does not support);
- an id that is not in `commits`;
- a `reword` without a message, or any other tuple of the wrong length (`reword` has 3 items, the others 2).

Do not change `commits`.

**Example** (the chapter's run)

```python
commits = {
    "c1": ("Add login form", "+login"),
    "c2": ("WIP", "+typo"),
    "c3": ("Add logout", "+logout"),
    "c4": ("temp debug notes", "+debug"),
}
run_todo(commits, [("pick", "c1"), ("squash", "c2"), ("pick", "c3"), ("drop", "c4")])
# [("Add login form\n\nWIP", ["+login", "+typo"]), ("Add logout", ["+logout"])]
run_todo(commits, [("reword", "c3", "Add a logout button"), ("fixup", "c2")])
# [("Add a logout button", ["+logout", "+typo"])]
```
