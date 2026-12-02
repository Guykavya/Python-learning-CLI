## Hint 1

A `Linear(a, b)` has `a * b` weights and `b` biases. How many `Linear` layers does this model have, and what are `a` and `b` for each?

## Hint 2

The program sums the weights of the two layers and the biases of the two layers separately, then adds them. The MACs use the same two
products as the weights, but no biases. Bytes: float32 is 4 bytes per parameter, int8 is 1.

## Hint 3

```text
weights = 64*1024 + 1024*10 = 65,536 + 10,240
biases  = 1024 + 10
params  = weights + biases
macs    = weights (same two products)
bytes per mac = 4*params / macs   (batch 64: divide again by 64)
```
