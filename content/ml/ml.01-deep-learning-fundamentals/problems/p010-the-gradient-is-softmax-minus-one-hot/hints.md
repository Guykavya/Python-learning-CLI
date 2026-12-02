## Hint 1

What is the one-hot vector of label `y = 2` with `C = 4` classes? Subtracting it from a row of probabilities changes only one entry:
which one, and by how much?

## Hint 2

Compute `p = softmax(z)` row-wise (stable). `p[np.arange(N), y] -= 1` subtracts 1 at the true class of every row at once. Then
remember where the `1/N` of the **mean** loss goes.

## Hint 3

```text
p = stable softmax of z along axis 1   (a new array)
p[arange(N), y] -= 1
return p / N
```
