# Back-of-envelope budget

Chapter section 1.2. Before you optimise anything, you can predict the size and the work of a model from its shape alone. The model here is
a small classifier: 64 inputs, one hidden layer of 1,024 units, 10 outputs (each `Linear` has a weight matrix and a bias vector).

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first: do the multiplications on paper
(or with a calculator, but not with Python). The thousands separator `,` is part of the output.

```python
n_in, hidden, n_out = 64, 1024, 10

weights = n_in * hidden + hidden * n_out
biases = hidden + n_out
params = weights + biases
macs = n_in * hidden + hidden * n_out

print(f"weights {weights:,} biases {biases:,}")
print(f"parameters {params:,}")
print(f"float32 bytes {params * 4:,}")
print(f"int8 bytes {params:,}")
print(f"macs per example {macs:,}")
print(f"bytes read per mac, batch 1: {params * 4 / macs:.2f}")
print(f"bytes read per mac, batch 64: {params * 4 / (64 * macs):.3f}")
```

## Example

For a model with one `Linear(3, 2)` the program would count `3 * 2 = 6` weights and `2` biases, so `8` parameters and `32` float32 bytes.

## After you answer

Which of the two numbers, `4.05` or `0.063`, tells you why a batch of 64 makes better use of the memory than a batch of 1? What does it
change for the question "will int8 make this model faster"?
