## Hint 1

Which axis of `W` is "one hidden unit"? Transpose so that each row is one unit, and add the bias as one more entry of that row.

## Hint 2

For unit `i`, compute its largest absolute difference to every unit at once with broadcasting: `np.max(np.abs(U - U[i]), axis=1)`.
How do you stop unit `i` from matching itself?

## Hint 3

```text
check W.ndim == 2 else ValueError
U = W.T  (or W.T with b as an extra column)
count = 0
for i in range(number of units):
    d = max(|U - U[i]|, axis=1); d[i] = inf
    if min(d) <= tol: count += 1
return count
```
