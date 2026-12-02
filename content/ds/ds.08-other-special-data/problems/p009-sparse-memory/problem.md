# Sparse memory

Chapter section 3.3. The chapter's 2,400 tickets became a 2,400 × 636 matrix with 1.5% non-zero entries: 12.2 MB dense against 0.29 MB sparse (CSR), a factor of 42. Real text is much bigger.

Write an explanation (about 200-300 words) in `answer.md` for a colleague who wants to load **100,000 documents × 50,000 words** into a NumPy array:

1. the size of the **dense** `float64` matrix, in gigabytes (show the multiplication);
2. the size of the same data as a **CSR** matrix with 60 non-zero entries per document (`float64` values, `int32` column indices and row pointers): the three arrays `data`, `indices`, `indptr`, and the ratio between the two sizes;
3. what the share of non-zero entries is, and why it is that small for text;
4. which operations **silently or loudly densify** a sparse matrix, and what to use instead (name at least three);
5. what the hashing trick (section 7.1) changes about the *vocabulary* memory.

## After you answer

Compare with the model answer and tick the checklist.
