## Hint 1

What is the program searching for, and what does `mid * mid < 2` tell you about where the root lies, left or right of `mid`?

## Hint 2

Start with `lo = 1.0`, `hi = 2.0`. Each step makes `mid` the average. If `mid * mid < 2` then `lo = mid`, otherwise `hi = mid`. The width `hi - lo` is divided by two every time. Write `mid` and `mid * mid` on paper for each step before you decide which side moves.

## Hint 3

```
lo, hi = 1.0, 2.0
for i in 1..6:
    mid = (lo + hi) / 2
    if mid*mid < 2: lo = mid else: hi = mid
    print i, lo, hi, hi - lo
print "estimate", (lo + hi) / 2
print "true value", 2 ** 0.5
```
Every value here is a sum of powers of two, so the squares are exact and the comparison is safe: no rounding trap. Python prints floats like `1.5` and `1.0` with at least one decimal digit, and `hi - lo` halves each step (1.0, 0.5, 0.25, ...).
