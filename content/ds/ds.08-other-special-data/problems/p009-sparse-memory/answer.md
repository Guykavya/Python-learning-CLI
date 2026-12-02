## Model answer

**Dense:** 100,000 × 50,000 entries × 8 bytes = 4 × 10^10 bytes = **40 GB**, more than the memory of most machines, and almost all of it zeros.

**CSR:** `nnz = 100,000 × 60 = 6,000,000`. `data` holds the values: 6,000,000 × 8 bytes = 48 MB. `indices` holds each value's column: 6,000,000 × 4 bytes = 24 MB. `indptr` marks where each row starts: (100,000 + 1) × 4 bytes ≈ 0.4 MB. Total ≈ **72.4 MB**, which is about **550 times smaller** (40 GB / 72.4 MB).

**Share of non-zeros:** 60 / 50,000 = 0.12%. A document uses a few dozen of the tens of thousands of words in the vocabulary; and word frequencies are heavy-tailed (Zipf), so most words occur in very few documents. The matrix gets sparser as the vocabulary grows, and its size depends only on the number of non-zero entries.

**What densifies:** `X.toarray()` / `X.todense()` (explicitly); centring (`X - X.mean(axis=0)` makes every entry non-zero); adding a constant to a sparse matrix; `StandardScaler()` with its default `with_mean=True`, which **refuses** sparse input for exactly this reason; PCA (needs dense input). Use instead: `StandardScaler(with_mean=False)` or no scaling, row normalisation (`sparse.diags(1/norms) @ X`), `TruncatedSVD` (LSA) instead of PCA, and models that accept sparse matrices (logistic regression, linear SVM, Naive Bayes).

**Hashing:** the matrix is just as sparse, but there is **no vocabulary dictionary** to build, store or ship: a `CountVectorizer` with 50,000 words keeps a `word -> column` dictionary, while `HashingVectorizer(n_features=2**16)` needs none (the price: collisions and no way back from a column to a word).

**Checklist: your answer should mention**
- [ ] ★ dense size: 100,000 x 50,000 x 8 bytes = 40 GB
- [ ] ★ CSR arrays: data 48 MB, indices 24 MB, indptr 0.4 MB, total about 72 MB
- [ ] the ratio, about 550 times
- [ ] non-zero share 0.12%: a document uses few words, and word frequencies are heavy-tailed
- [ ] at least three densifying operations (toarray, centring, StandardScaler, PCA) and alternatives
- [ ] hashing removes the vocabulary dictionary (not the matrix)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
