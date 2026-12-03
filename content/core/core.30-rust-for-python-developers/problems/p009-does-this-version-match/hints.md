## Hint 1

Split the problem in two: (1) turn one requirement part into a **lower bound** and an optional **upper bound**
(as tuples), (2) check the version against every part. For the caret and the tilde, which position of the
version is the one that must not change? Where does that position come from when the leading numbers are zero?

## Hint 2

```
parse "major.minor.patch" -> tuple of ints;  pad = numbers + [0] * (3 - len(numbers))
for each part in req.split(","):  part = part.strip()
    "*"            -> ok
    ">=" ">" "<=" "<" "="  -> compare pad(...) with the version tuple
    "~" -> low = pad ; bump index 0 if only 1 number was given, else index 1
    "^" or none -> low = pad ; bump index = first non-zero number among the GIVEN numbers,
                   or the last given number if all given are zero
    upper = given[:i] + [given[i] + 1] + zeros     (as a 3-tuple)
    ok  if  low <= version < upper
version matches if every part is ok
```
