## Hint 1

What must you remember about each **name**: is it a value or a reference, and what is its state (owned or
moved; live or ended)? For each reference, which value does it point at, and is it mutable? To ask "is a live
mutable reference to `a` alive?", what do you have to scan? Write the check order for each statement kind on
paper before you code, using the table.

## Hint 2

```
kind[name]  = "value" | "ref"        state[name] = "owned"/"moved"  or  "live"/"ended"
target[ref] = (value name, is_mutable)
live(a)     = [(r, m) for r in target if target[r] points at a and state[r] == "live"]

for number, raw in enumerate(text.splitlines(), start=1):
    line = raw.strip();  skip if empty or starts with "#"
    op, *args = line.split()
    code = None
    let (1 arg):  redefined?  else create
    move/clone/borrow/borrow_mut (2 args): src, new = ...
        unknown-name -> wrong-kind -> use-after-move -> (op-specific conflict) -> redefined -> apply the effect
    use (1 arg), end (1 arg): their own short chains
    anything else (unknown word or wrong argument count): bad-statement
    if code: errors.append((number, code))
```

Take the **same** `if / elif` chain for all four two-argument statements and only vary the conflict check.
