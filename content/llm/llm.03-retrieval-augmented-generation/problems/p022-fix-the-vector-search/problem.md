# Fix the vector search

Chapter section 5.2. This problem is the module's `fix` assessment. A teammate's `search(vectors, query, k=3, allowed=None)` "works" in a demo, but users report odd results: very long chunks always come first, the best match is never shown, and filtered searches return fewer results than asked. `starter.py` has their code with **three bugs**. Fix them.

What it must do:

- the similarity is the **cosine**: normalise the stored vectors and the query (zero rows stay zero) and take the dot product;
- return up to `k` pairs `(index, similarity)`, **best first**, ties broken by the lower index;
- `allowed` (a boolean array, one entry per vector) restricts the candidates **before** the top `k` is taken, so a filtered search still returns `k` results when `k` allowed vectors exist; a filtered-out vector is never returned.
