## Hint 1

Split the work into three small pieces: (1) turn `"2.34.2"` into a tuple of ints, (2) split a spec like
`"requests>=2.31,<3"` into its name and its list of conditions, (3) test one condition against one
locked version. Which piece can you test on its own first? What do you do with `2.0` versus `2.0.0`?

## Hint 2

```
version_tuple(text):   ints = [int(p) for p in text.split(".")]
                       remove trailing zeros from ints; return tuple(ints)

for each spec in deps:
    name  = leading name characters, normalised
    rest  = what is left; conditions = rest.split(",") if rest else []
    if name not in locked:                       -> bad
    else for each condition:
        op  = "==" or ">=" or "<"  (check the two-letter ones first!)
        want = version_tuple(text after op)
        have = version_tuple(locked[name])
        ok  = have == want / have >= want / have < want
        any condition not ok                      -> bad
return sorted(bad names)
```
