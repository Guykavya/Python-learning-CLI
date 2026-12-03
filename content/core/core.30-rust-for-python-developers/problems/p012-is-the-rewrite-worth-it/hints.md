## Hint 1

Write the new running time first as a number, with the old time equal to 1. Which part of it does not change,
and what happens to the part you improve? Then, which special values of `fraction` and `speedup` make that
formula divide by zero or misbehave, and what should happen for each?

## Hint 2

```
overall_speedup(fraction, speedup):
    if fraction < 0 or fraction > 1: raise ValueError
    if speedup <= 0:                 raise ValueError
    improved = 0 if speedup is math.inf else fraction / speedup
    new_time = (1 - fraction) + improved
    if new_time == 0: return math.inf
    return 1 / new_time
worth_it: return overall_speedup(fraction, speedup) >= minimum
```
(`fraction / math.inf` is already `0.0` in Python, so the special case for infinity is only needed for the
final division.)
