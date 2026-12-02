- **A dict comprehension over a list with repeats**: the repeated word gets its *last* index and an id in the middle is never used;
  `len(tok)` no longer equals the number of distinct tokens.
- **Not lower-casing the word list**: `"Film"` in the vocabulary can never match, because the text is lower-cased first.
- **Special tokens in another order**: models and tests rely on `[PAD]` being 0 (padding) and `[UNK]` 1.
- **`do_lower_case=False`**: `"Good"` becomes `[UNK]`.
