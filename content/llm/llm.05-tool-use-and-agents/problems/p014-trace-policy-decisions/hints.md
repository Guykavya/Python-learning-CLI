## Hint 1

For each call, walk down `decide` and stop at the first `return`: is the tool allowed (all 7 are)? Is `calls_so_far[tool]` already at the limit (`>=`)? What is the risk, given what exists in the folder **now**? Is every path inside a writable folder (for a change)? Is the risk in `ask_for`?

## Hint 2

```text
call 3: notes/new.txt does not exist -> risk "write" -> inside notes -> allow write
call 4: notes/ideas.txt exists      -> risk "destructive" -> inside notes -> ask
call 5: trash 4 so far < 5          -> destructive -> ask
call 6: trash 5 so far >= 5         -> deny (limit), before the path is even looked at
call 7: "notes2" parts ["notes2"] are not ["notes"] -> deny
call 8: resolve raises PathEscape   -> the program prints "raised PathEscape: ..."
```
