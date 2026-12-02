## Hint 1

For each of `shared`, `copied`, `back` and `f`, ask one question: does it own new memory, or does it look at memory that already
exists? Which existing memory?

## Hint 2

`shared` and `n` are one set of numbers. `copied` and `back` are a second set (`numpy()` does not copy). `f` is a third set: `float()`
must convert float64 to float32, so it cannot share. `mul_` works in place.

## Hint 3

```text
n = shared = [10, 2, 3]           copied = [1, 2, 3]
shared *= 2  ->  n = [20, 4, 6]
back[1] = -5 -> copied = [1, -5, 3]
f = float32 copy of n, f[2] = 0 -> n unchanged
```
