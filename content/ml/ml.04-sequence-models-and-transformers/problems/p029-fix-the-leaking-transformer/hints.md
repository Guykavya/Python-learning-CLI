## Hint 1

A loss far below `ln V` on random tokens means the prediction at position `t` uses the token at `t + 1`. Which part of the model
decides which positions a query may look at?

## Hint 2

Print the `allowed` matrix for `T = 4`. Row `i` is a query, column `j` a key. Which cells should be `True` for a language model?

## Hint 3

```text
allowed must be the LOWER triangle with the diagonal (key j <= query i): torch.tril(torch.ones(T, T, dtype=torch.bool))
```
