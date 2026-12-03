def hooks_to_run(hooks, changed_files):
    """Return the ids of the hooks that run, in config order."""
    ids = []
    for hook in hooks:
        pattern = hook.get("files")
        for path in changed_files:
            if pattern is None or path == pattern:
                ids.append(hook["id"])
                break
    return ids
