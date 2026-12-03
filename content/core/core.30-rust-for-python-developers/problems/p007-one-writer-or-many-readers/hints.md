## Hint 1

What must you remember while walking through the statements? For each live borrow, which value does it point
at, and is it mutable? When a new request arrives, which live borrows are the ones that matter? What do you do
with a request that fails, and with an `end` of a name you do not know?

## Hint 2

```
live = {}                     # borrow name -> (target, is_mutable)
bad = []
for index, st in enumerate(statements, start=1):
    if st[0] == "end":        live.pop(st[1], None) ; continue
    kind, name, target = st
    others = [m for (t, m) in live.values() if t == target]      # the live borrows of the same value
    if kind == "borrow":      conflict = any(others)               # any mutable one?
    else:                     conflict = len(others) > 0           # any one at all
    if conflict:  bad.append(index)
    else:         live[name] = (target, kind == "borrow_mut")
return bad
```
