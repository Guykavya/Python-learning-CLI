# Is the rewrite worth it?

Making one part of a program faster does not make the whole program that much faster (Amdahl's law, chapter
section 10.1). If a fraction `f` of the running time is spent in the part you improve, and that part becomes
`s` times faster, then

```text
new time        = (1 - f) + f / s            (the old time counts as 1)
overall speedup = 1 / ((1 - f) + f / s)
```

Copy `starter.py` to `solution.py` and write two functions:

```python
overall_speedup(fraction, speedup)          # -> float: the speedup of the whole program
worth_it(fraction, speedup, minimum)        # -> bool: is overall_speedup(...) >= minimum ?
```

Rules:

- `fraction` must be between 0 and 1 (both allowed), otherwise raise `ValueError`.
- `speedup` must be greater than 0, otherwise raise `ValueError`. A speedup below 1 means the part got
  **slower** (the chapter measured that `sum_list` in Rust was about twice as slow as `sum`).
- `speedup` may be `math.inf` (the part becomes free). Then the result is `1 / (1 - fraction)`.
  If `fraction` is `1` and the speedup is infinite, the new time is 0: return `math.inf` (do not crash with
  `ZeroDivisionError`).
- `worth_it` uses the same checks (it raises the same `ValueError`s) and compares with `>=`: reaching the
  minimum **exactly** counts as worth it.

**Example** (the numbers of the chapter's table)

```python
overall_speedup(0.9, 10)       # 5.263157894736842   (not 10x)
overall_speedup(0.1, 10)       # 1.0989010989010988
overall_speedup(0.9, math.inf) # 10.0 (about: 1 / (1 - 0.9))
worth_it(0.6, 30, 2.0)         # True  (60 of 100 seconds made 30x faster: 2.38x overall)
```
