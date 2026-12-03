## Approach

Look up `on` under both possible keys, then branch on its type. Text and list forms have no options, so the answer
is a plain comparison. For the dict form, the event must be a key; its options may be `None`, which `or {}` turns into
an empty dict. A missing branch skips the filters (the decision of the statement). Otherwise `branches` is an
allow-list (only checked when the key exists, because an empty allow-list would mean "nothing matches") and
`branches-ignore` is a deny-list.

## Code

```python
from fnmatch import fnmatchcase


def triggers(workflow, event, branch=None):
    on = workflow.get("on", workflow.get(True))
    if on is None:
        return False
    if isinstance(on, str):
        return on == event
    if isinstance(on, list):
        return event in on
    if event not in on:
        return False
    rules = on[event] or {}
    if branch is None:
        return True
    allowed = rules.get("branches")
    ignored = rules.get("branches-ignore", [])
    if allowed is not None and not any(fnmatchcase(branch, p) for p in allowed):
        return False
    return not any(fnmatchcase(branch, p) for p in ignored)
```

## Complexity

O(p) pattern comparisons for p patterns.

## Another way

Real GitHub patterns are not `fnmatch` patterns: `*` stops at `/` and `**` crosses it, and `!` negates a pattern inside
`branches`. For a pull request, `branches` filters on the **target** branch. A faithful model would translate the
patterns to regular expressions; this chapter keeps the simple model and says so.
