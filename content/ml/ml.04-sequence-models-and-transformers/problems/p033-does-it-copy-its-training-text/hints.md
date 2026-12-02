## Hint 1

`"cat sat" in "the cat sat on"` is a substring test in Python. If `s[i:i+n]` occurs in `train`, does `s[i:i+n-1]`? What does that
tell you about how to search for the longest `n`?

## Hint 2

Start at `n = 5` and grow while the next longer prefix still occurs and `n < cap`. At the end, `n` is the answer only if `s[i:i+n]`
itself occurs (if even the first 5 characters do not, the answer is 0).

## Hint 3

```text
for i in range(0, len(s) - cap, step):
    n = 5; while n < cap and s[i:i+n+1] in train: n += 1
    best.append(n if s[i:i+n] in train else 0)
return float(mean(best)) if best else 0.0
```
