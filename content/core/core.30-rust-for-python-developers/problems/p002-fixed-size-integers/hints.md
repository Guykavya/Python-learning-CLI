## Hint 1

How many different values does a type of `n` bits hold? Write the lowest and highest value for the unsigned
case first (the chapter prints them), then ask what changes for a signed type. For wrapping: what happens
to a number when you divide it by the size of the range and keep the remainder? What must you do about the
lower bound being negative for `i8`?

## Hint 2

```
bits   = the number in the type name;  signed = name starts with "i"
size   = 2 ** bits
lo, hi = (-(size // 2), size // 2 - 1) if signed else (0, size - 1)
wrapping_add: total = a + b ;  return lo + (total - lo) % size      # shift so that lo becomes 0
checked_add:  total = a + b ;  return total if lo <= total <= hi else None
```

Python's `%` always gives a result between 0 and `size - 1`, even for negative numbers: that is what makes
the `lo + (total - lo) % size` trick work.
