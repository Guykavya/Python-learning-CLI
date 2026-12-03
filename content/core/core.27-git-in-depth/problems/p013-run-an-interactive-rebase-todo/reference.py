SIZES = {"pick": 2, "reword": 3, "squash": 2, "fixup": 2, "drop": 2}


def run_todo(commits, todo):
    result = []
    for line in todo:
        command = line[0]
        if command not in SIZES:
            raise ValueError(f"unknown command {command!r}")
        if len(line) != SIZES[command]:
            raise ValueError(f"{command} needs {SIZES[command]} items, got {line!r}")
        cid = line[1]
        if cid not in commits:
            raise ValueError(f"unknown commit {cid!r}")
        message, change = commits[cid]
        if command == "pick":
            result.append([message, [change]])
        elif command == "reword":
            result.append([line[2], [change]])
        elif command in ("squash", "fixup"):
            if not result:
                raise ValueError(f"cannot {command} {cid}: there is no commit before it")
            result[-1][1].append(change)
            if command == "squash":
                result[-1][0] += "\n\n" + message
    return [(message, changes) for message, changes in result]
