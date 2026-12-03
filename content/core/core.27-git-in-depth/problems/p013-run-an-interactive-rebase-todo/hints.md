## Hint 1

Keep a list `result` of the new commits, each a `[message, changes]` list that you can still change. Walk the todo
lines in order. Before anything else, check each line: is the command known, does it have the right number of
items, and is the id in `commits`? Then: `pick` and `reword` append a new entry; `squash` and `fixup` change the
**last** entry (what if there is none?); `drop` does nothing.

## Hint 2

```
result = []
for line in todo:
    command = line[0]
    check: command in the five words, len(line) == (3 if reword else 2), line[1] in commits   else ValueError
    message, change = commits[line[1]]
    pick:   result.append([message, [change]])
    reword: result.append([line[2], [change]])
    squash / fixup:
        if result is empty: ValueError
        result[-1][1].append(change)
        squash only: result[-1][0] += "\n\n" + message
    drop:   nothing
return [(message, changes) for message, changes in result]
```
