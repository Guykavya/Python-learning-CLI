## Approach

A dictionary of live borrows, `name -> (target, is_mutable)`. Before accepting a request, look only at the live
borrows of the **same target**. A shared request is blocked by a mutable one; a mutable request is blocked by
anything. A blocked request is recorded and has no effect, so it never blocks later statements.

## Code

```python
def check_borrows(statements):
    live = {}
    bad = []
    for index, st in enumerate(statements, start=1):
        if st[0] == "end":
            live.pop(st[1], None)
            continue
        kind, name, target = st
        others = [mutable for (t, mutable) in live.values() if t == target]
        if kind == "borrow":
            conflict = any(others)
        else:
            conflict = len(others) > 0
        if conflict:
            bad.append(index)
        else:
            live[name] = (target, kind == "borrow_mut")
    return bad
```

## Complexity

O(n * b) for n statements and at most b live borrows (each request scans the live ones). Keeping a counter per
value would make each statement O(1).

## Another way

Counters per target: `shared[target]` and `mutable[target]`, exactly the `can_borrow(kind, shared, mutable)`
function of section 4.5. It is faster, but you then need the borrow's target when it ends, so you still keep a
dictionary `name -> (target, kind)`.
