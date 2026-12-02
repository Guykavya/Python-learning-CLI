## Hint 1

`np.linalg.norm(m, axis=-1, keepdims=True)` gives one length per row with a shape that broadcasts back over the row. How can you replace the zeros among those lengths before dividing, so zero rows stay zero?

## Hint 2

```text
norms = norm(m, axis=-1, keepdims=True);  return m / np.where(norms == 0, 1, norms)
cosine(a, b) = float(normalise(a) @ normalise(b))
```
