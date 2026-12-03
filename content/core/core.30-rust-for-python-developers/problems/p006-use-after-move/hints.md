## Hint 1

What do you need to remember while you walk through the list, and for which names? Which statements need a
name to be valid, and which statement kinds only **create** a name? In what order should a `move` do its two
jobs: check the source, or create the destination?

## Hint 2

```
valid = set()
for index, st in enumerate(statements, start=1):
    kind = st[0]
    if kind == "let":     valid.add(st[1])
    elif kind == "use":   if st[1] not in valid: return index
    elif kind == "clone": if st[1] not in valid: return index ; valid.add(st[2])
    elif kind == "move":  if st[1] not in valid: return index ; valid.remove(st[1]) ; valid.add(st[2])
return None
```

Remove the source **before** adding the destination: then `("move", "a", "a")` leaves `a` valid.
