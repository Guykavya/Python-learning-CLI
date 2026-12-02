## Approach

A layer joins two neighbouring sizes `a → b`: `a·b` weights plus `b` biases (one per output unit). Sum over the neighbouring pairs.
A list of 0 or 1 sizes has no pairs, so the sum is 0 without any special case.

## Code

```python
def n_params(sizes):
    return sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))
```

## Cost

`O(L)` for `L` layers. No arrays are built, so it works for networks far too big to allocate.

## Another way

`(a + 1) * b` per layer: think of the bias as one extra input that is always 1. That view (a "ones column", as in ds.06) explains
why there is one bias per **output**.
