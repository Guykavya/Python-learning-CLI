# Does this event run the workflow?

The `on:` key of a workflow says which events start it (chapter section 1.3). Write

```python
triggers(workflow, event, branch=None)
```

It returns `True` when `event` (a text such as `"push"`) starts the workflow, and `False` otherwise. `branch` is the
branch name of the event, or `None` when you do not give one.

**The `on` key.** A workflow is a dict. The key is the text `"on"` in a hand-written dict, but **`True`** in a dict that
PyYAML made from a file (YAML 1.1 reads `on` as a boolean, section 1.2). Your function must accept both: use
`workflow.get("on", workflow.get(True))`. A workflow without any `on` key never runs: return `False`.

**The three shapes of `on`.**

- A text, `on: "push"`: the workflow runs for that one event.
- A list, `on: ["push", "pull_request"]`: it runs for any event in the list. (No branch filter is possible here, so the
  `branch` argument does not matter.)
- A dict, `on: {"push": {...}, "pull_request": None}`: the events are the keys. The value of an event may be `None`
  or `{}` (no options), or a dict of options.

**Branch filters (dict form only).** For an event with a dict of options, these keys count:

- `branches`: a list of patterns. If the key is present, the branch must match **at least one** pattern.
- `branches-ignore`: a list of patterns. The branch must match **none** of them.

Both rules are applied when both keys are present (the real GitHub does not allow both together; this model is
simply strict: the branch must pass both). Patterns use `fnmatch.fnmatchcase`, so they are **case-sensitive**, and `*`
matches **any** text **including `/`** in this simplified model (`release/*` matches `release/1.2` and also
`release/1.2/rc1`). Other option keys (for example `tags` or `paths`) are ignored.

**Decision for a missing branch.** When `branch` is `None`, the question is only "is the event listed?": the branch
filters are **not applied**, so a listed event returns `True` even when it has `branches` or `branches-ignore`. (An
event with options but called with a branch is filtered as above.) An event that is not listed returns `False`
whatever the branch.

**Example**

```python
wf = {"on": {"push": {"branches": ["main", "release/*"]}, "pull_request": None}}
triggers(wf, "push", "main")                 # True
triggers(wf, "push", "release/1.2")          # True
triggers(wf, "push", "feature/x")            # False   (no pattern matches)
triggers(wf, "pull_request", "feature/x")    # True    (no options: no filter)
triggers(wf, "workflow_dispatch")            # False   (not listed)
triggers({True: "push"}, "push")             # True    (the key PyYAML produces)
```
