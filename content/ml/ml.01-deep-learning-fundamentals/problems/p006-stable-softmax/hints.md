## Hint 1

Why does `softmax(z)` equal `softmax(z − c)` for any constant `c`? Which constant makes the largest exponent exactly 0?

## Hint 2

For a 2-D input each row needs its **own** maximum and its **own** sum. `z.max(axis=-1, keepdims=True)` gives shape `(N, 1)`, which
broadcasts against `(N, C)`; for a 1-D input the same call gives shape `(1,)`, which also works.

## Hint 3

```text
m = max of z along the last axis, keepdims=True
e = exp(z - m)
return e / (sum of e along the last axis, keepdims=True)
```
