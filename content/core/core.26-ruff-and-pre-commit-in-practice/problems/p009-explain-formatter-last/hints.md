## Hint 1

Think of the two tools as two jobs: one changes **what the program says** (removes an import, rewrites a comparison)
and one changes **how it looks**. If the look job runs first and the other job edits the file afterwards, who has
the last word on the look? What does `ruff format --check` do, and when does it pass?

## Hint 2

```
answer 1: fix edits can leave uneven layout (a blank line where an import was, "tax = 0.2" spacing) ->
          the formatter must be the LAST tool that touches the file; otherwise "ruff format --check" fails.
answer 2: safe  = cannot change behaviour (unused import, trailing space)
          unsafe = might change behaviour (== None -> is None for a type with its own ==;
                   seen=[] -> seen=None changes what every call does)
answer 3: run with --diff first, read it, then apply; do not turn it on blindly.
```
