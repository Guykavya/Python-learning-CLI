# Symmetric int8 quantisation

Chapter sections 3.1 and 3.2. Quantisation stores each number in fewer bits. The simplest scheme is **symmetric**: one **scale** for the
whole array, no offset, so that 0.0 stays 0.

Write two functions (NumPy only):

- `quantise_symmetric(values, bits=8)` returns `(q, scale)`. With `qmax = 2**(bits - 1) - 1` (127 for 8 bits), the scale is
  `max(abs(values)) / qmax`, and `q = round(values / scale)` clipped to `[-qmax, qmax]` as an `int8` array. If every value is 0 the peak is
  0: use `scale = 1.0` so that nothing divides by zero.
- `dequantise(q, scale)` returns `q * scale` as a `float32` array.

The input array must not be modified. Use `np.round` (it rounds exact halves to the even integer; that is fine).

## Example

```python
v = np.array([-0.30, -0.05, 0.00, 0.12, 0.45], dtype=np.float32)
q, scale = quantise_symmetric(v)     # scale = 0.45 / 127 = 0.003543
q                                    # [-85, -14, 0, 34, 127]
dequantise(q, scale)                 # about [-0.3012, -0.0496, 0.0, 0.1205, 0.45]
```

The error of every value is at most `scale / 2`: half a step.
