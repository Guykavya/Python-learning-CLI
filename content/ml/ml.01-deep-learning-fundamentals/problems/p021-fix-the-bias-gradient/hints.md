## Hint 1

Run the gradient check per parameter. Which ones fail, and by what factor? Compare that factor with the batch size.

## Hint 2

`dlogits` already holds the `1/N` of the mean loss. The bias is added to every row of the batch, so its gradient collects one
contribution from every row. Collecting means adding. What does `.mean(axis=0)` do on top of that?

## Hint 3

```text
db2 = dlogits summed over axis 0
db1 = dz1 summed over axis 0
(both lines had .mean; the weight lines stay as they are)
```
