## Approach

Three dictionaries: `kind` (value or reference), `state` (owned/moved or live/ended) and `target` (which value a
reference points at, and whether it is mutable). Every statement computes at most one error code by an
`if/elif` chain in the order of the table; only when no code is found does the statement change the state.
That gives rules 1 and 2 for free: one error per statement, and a failed statement has no effect.

## Code

```python
def check_program(text):
    errors = []
    kind = {}      # name -> "value" | "ref"
    state = {}     # value: "owned"|"moved"; ref: "live"|"ended"
    target = {}    # ref -> (value name, mutable?)

    def live_borrows(value):
        return [(r, m) for r, (v, m) in target.items() if v == value and state[r] == "live"]

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        op, *args = line.split()
        code = None
        if op == "let" and len(args) == 1:
            (a,) = args
            if a in kind:
                code = "redefined"
            else:
                kind[a], state[a] = "value", "owned"
        elif op in ("move", "clone", "borrow", "borrow_mut") and len(args) == 2:
            new, src = (args[0], args[1]) if op in ("borrow", "borrow_mut") else (args[1], args[0])
            live = live_borrows(src) if src in kind and kind[src] == "value" else []
            if src not in kind:
                code = "unknown-name"
            elif kind[src] != "value":
                code = "wrong-kind"
            elif state[src] == "moved":
                code = "use-after-move"
            elif op == "move" and live:
                code = "move-while-borrowed"
            elif op == "clone" and any(m for _, m in live):
                code = "use-while-mut-borrowed"
            elif op == "borrow" and any(m for _, m in live):
                code = "borrow-conflict"
            elif op == "borrow_mut" and live:
                code = "borrow-conflict"
            elif new in kind:
                code = "redefined"
            else:
                if op == "move":
                    state[src] = "moved"
                    kind[new], state[new] = "value", "owned"
                elif op == "clone":
                    kind[new], state[new] = "value", "owned"
                else:
                    kind[new], state[new] = "ref", "live"
                    target[new] = (src, op == "borrow_mut")
        elif op == "use" and len(args) == 1:
            (x,) = args
            if x not in kind:
                code = "unknown-name"
            elif kind[x] == "value":
                if state[x] == "moved":
                    code = "use-after-move"
                elif any(m for _, m in live_borrows(x)):
                    code = "use-while-mut-borrowed"
            elif state[x] == "ended":
                code = "use-after-end"
        elif op == "end" and len(args) == 1:
            (r,) = args
            if r not in kind:
                code = "unknown-name"
            elif kind[r] != "ref":
                code = "wrong-kind"
            elif state[r] == "ended":
                code = "use-after-end"
            else:
                state[r] = "ended"
        else:
            code = "bad-statement"
        if code:
            errors.append((number, code))
    return errors
```

## Complexity

O(n * r) for n statements and r references (each statement that needs the live borrows of a value scans the
references). Keeping a live list per value would make it O(n).

## Another way

Make the order of checks **data**: a list of `(test, code)` pairs per statement kind, walked until one test is
true. It makes the "first failing check" rule visible in the code and easy to extend. Real compilers go further:
they do not use `end` but compute where each borrow is last used (non-lexical lifetimes).
