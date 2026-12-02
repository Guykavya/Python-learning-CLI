# Count the parameters

Chapter section 2.1. A layer from `a` inputs to `b` outputs has a weight matrix of shape `(a, b)` and a bias of shape `(b,)`.

Write `n_params(sizes)` that returns the total number of parameters (weights **and** biases) of a fully connected network with layer
sizes `sizes`, as an `int`, without building any arrays.

- `sizes[0]` is the input size, `sizes[-1]` the output size, everything between is a hidden layer.
- A list with fewer than two sizes describes no layer at all: return `0`.

## Example

```text
n_params([2, 8, 1])        ->  33        (2*8 + 8) + (8*1 + 1) = 24 + 9
n_params([784, 128, 10])   ->  101770    (784*128 + 128) + (128*10 + 10)
n_params([5])              ->  0
```
