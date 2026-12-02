# LSA embedder: fit on the library

Chapter section 5.2. **Latent semantic analysis** learns from the library itself which words occur in similar contexts, so a query can match a passage that uses a **related** word. Write `LSAEmbedder(dim=48)` (the chapter's `tokenize` is given):

- `fit(texts)`: `docs = [set(tokenize(t))]`; the vocabulary is the **sorted** set of all words, `vocab = {word: column}`; `df` = number of documents containing each word; `idf = log((1 + n) / (1 + df)) + 1`; build the TF-IDF matrix (below); `_, _, vt = np.linalg.svd(matrix, full_matrices=False)`; keep `components = vt[:min(dim, vt.shape[0])]`; return `self`.
- TF-IDF of a list of texts: one row per text; for each word **in the vocabulary**, `(1 + log(count)) × idf[word]` (words not in the vocabulary are ignored).
- `embed(texts)`: TF-IDF rows times `components.T`, each row normalised to unit length (a text with no known words gives a **zero** row).
- `save(path_prefix)` writes `path_prefix + ".npz"` (the arrays `idf` and `components`) and `path_prefix + ".json"` (`{"vocab": ..., "dim": ...}`); the class method `load(path_prefix)` returns an embedder that embeds exactly like the saved one.

Do not test or rely on the **signs** of SVD components: they can flip between NumPy builds. Similarities do not change.
