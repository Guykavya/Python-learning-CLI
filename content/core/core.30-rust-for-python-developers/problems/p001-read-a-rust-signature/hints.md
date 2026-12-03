## Hint 1

Which characters mark the start and the end of the parameter list? What is left on the left of the first
one (the name, after the word `fn`) and on the right of the last one (maybe `-> type`)? And what must you
remove first so that a body in braces cannot confuse you?

## Hint 2

```
head   = text up to the first "{", stripped
open_  = index of "(" ;  close = index of the last ")"
name   = the word after "fn" in head[:open_]
inside = head[open_+1 : close]          # "a: i32, b: i32"
params = [] if inside is blank, else for each piece in inside.split(","): split at the first ":" and strip both sides
rest   = head[close+1:].strip()         # "-> i32" or ""
ret    = rest after "->" (stripped) if rest starts with "->" else None
```
