# Vector index with a filter

Chapter section 5.2. A vector index stores one vector per chunk and returns the chunks most similar to a query vector. Write `VectorIndex(vectors)` with `search(query_vec, k=10, allowed=None)`:

- store the vectors **normalised** to unit length (zero rows stay zero); normalise the query too; the similarity is the dot product (the cosine);
- `allowed`, if given, is a boolean array with one entry per vector: only allowed vectors may be returned. Apply it **before** taking the top `k` (set the others to `−inf`), so a filter never shrinks the result below `k` when enough allowed vectors exist;
- return up to `k` pairs `(index, similarity)` as Python `int` and `float`, best first, **ties broken by the lower index** (`np.argsort(-sims, kind="stable")`), never including a filtered-out vector (an infinite similarity);
- if fewer than `k` vectors are allowed, return fewer.

## Example

```text
vectors [[1, 0], [0, 1], [1, 1]], query [1, 0.2], k 2         ->  [(0, 0.981), (2, 0.832)]
same with allowed [False, True, True]                         ->  [(2, 0.832), (1, 0.196)]
```
