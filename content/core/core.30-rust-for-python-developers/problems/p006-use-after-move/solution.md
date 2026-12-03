## Approach

Keep the set of valid names. Walk the statements with `enumerate(..., start=1)`. A `let` adds a name; a `use`
only checks; a `clone` checks the source and adds the destination; a `move` checks the source, removes it, and
adds the destination. The first failed check ends the walk with its index.

## Code

```python
def check_moves(statements):
    valid = set()
    for index, st in enumerate(statements, start=1):
        kind = st[0]
        if kind == "let":
            valid.add(st[1])
        elif kind == "use":
            if st[1] not in valid:
                return index
        elif kind == "clone":
            if st[1] not in valid:
                return index
            valid.add(st[2])
        elif kind == "move":
            if st[1] not in valid:
                return index
            valid.remove(st[1])
            valid.add(st[2])
    return None
```

## Complexity

O(n) for n statements; set operations are O(1) on average.

## Another way

A dictionary `name -> "owned" | "moved"` (like `MiniOwner` in section 4.3) records **why** a name is not valid, which
you need to print a good error message ("moved at line 3"). Section 12 uses that richer state for the whole mini
borrow checker.
