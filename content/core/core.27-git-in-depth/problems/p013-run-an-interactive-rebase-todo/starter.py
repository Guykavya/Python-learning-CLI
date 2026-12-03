def run_todo(commits, todo):
    """Run a rebase todo list; return [(message, changes), ...] oldest first."""
    result = []
    for command, cid in todo:
        message, change = commits[cid]
        if command == "pick":
            result.append((message, [change]))
    return result
