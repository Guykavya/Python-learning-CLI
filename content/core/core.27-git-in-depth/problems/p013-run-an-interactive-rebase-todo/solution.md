## Approach

The chapter's `run_todo` (section 6.3), extended with `reword` and `fixup` and with checks that make every bad line
fail loudly. The result is built as mutable `[message, changes]` entries, because `squash` and `fixup` change the
last one; at the end each is turned into a tuple. Each entry gets a **new** list of changes, so the result never
shares a list with `commits`.

## Code

```python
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
```

## Complexity

O(n) for `n` todo lines (each string join is short).

## Another way

Map each command to a small function (`{"pick": do_pick, "squash": do_squash, ...}`) and call
`HANDLERS[command](result, commits, line)`. Adding `edit` or `exec` later is then one more entry. Git itself parses
the todo file line by line into such a list of commands before it runs any of them, so a typo on line 7 is reported
before line 1 is replayed; this version would stop at line 7 after doing the first six, which is fine because it
changes nothing outside the function.
