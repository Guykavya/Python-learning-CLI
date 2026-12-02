## Hint 1

Three properties go wrong in this problem: dtype, value range and shape. What does `torch.tensor(X).dtype` give for a `uint8` array?
How many dimensions does a convolution expect, and which one is the channel?

## Hint 2

`torch.tensor(X, dtype=torch.float32)` makes a float **copy**, so nothing you do to it reaches `X`. Then divide by 16 and reshape.

## Hint 3

```text
t = float32 copy of X
t = t / 16
return t.reshape(N, 1, 8, 8)
```
