## Hint 1

How many layers does `[2, 8, 1]` have? Which two numbers describe the first layer, and which two the second?

## Hint 2

`zip(sizes[:-1], sizes[1:])` gives the pairs `(a, b)` of neighbouring sizes. Each pair contributes `a*b` weights and `b` biases.

## Hint 3

```text
total = 0
for each neighbouring pair (a, b):
    total += a*b + b
return total
```
