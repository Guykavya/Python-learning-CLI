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
