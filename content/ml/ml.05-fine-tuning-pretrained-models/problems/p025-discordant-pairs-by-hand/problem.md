# Discordant pairs by hand

Chapter section 7.2. Put two models' results on the same `n` examples in a 2 × 2 table:

| | B right | B wrong |
|---|---|---|
| **A right** | `a` (both right) | `b` (only A) |
| **A wrong** | `c` (only B) | `d` (both wrong) |

Accuracy of A is `(a + b) / n`, of B `(a + c) / n`, so

```
acc_A − acc_B = (b − c) / n
```

The **concordant** cells `a` and `d` cancel: an example both models get right (or both wrong) says nothing about which is better.
Only the **discordant** pairs `b` and `c` carry information, which is why McNemar's test looks only at `b` against `b + c`, and why
a paired comparison is much sharper than two separate confidence intervals: with 1,066 test reviews and 90% shared answers, the
comparison really rests on the ~100 disagreements.

Write `discordant(correct_a, correct_b)`: given two equal-length sequences of booleans (or 0/1), return a tuple `(b, c, diff)` with
`b` and `c` as `int`s and `diff = (b - c) / n` as a `float`. Raise `ValueError` if the lengths differ or are 0. The tests compare with
a plain loop and with the two accuracies.

## Example

```python
discordant([1, 1, 0, 1, 0, 1, 1, 0], [1, 0, 1, 1, 0, 0, 1, 1])     # (2, 2, 0.0)
```
