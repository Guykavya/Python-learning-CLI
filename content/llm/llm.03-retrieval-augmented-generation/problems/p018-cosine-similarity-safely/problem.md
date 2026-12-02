# Cosine similarity, safely

Chapter section 5.1. Vector search compares **directions**, not lengths: the cosine of the angle between two vectors. If every vector is scaled to unit length, the cosine is just the dot product. Write:

- `normalise(m)`: scale every row of a 2-D array (or a single 1-D vector) to length 1, along the last axis. A **zero** row has no direction: leave it as zeros (no division by zero, no `nan`). Return a new float array; do not change the input.
- `cosine(a, b)`: the cosine similarity of two 1-D vectors, a Python `float`; `0.0` if either is a zero vector.

## Example

```text
normalise([[3, 4], [0, 0]])  ->  [[0.6, 0.8], [0, 0]]
cosine([1, 0], [1, 1])       ->  0.7071
```
