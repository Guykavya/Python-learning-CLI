## Walk-through

- word bigrams: `not good`, `good at`, `at all` → sorted `['at all', 'good at', 'not good']`.
- `" cat "` → `' ca'`, `'cat'`, `'at '` → sorted `[' ca', 'at ', 'cat']`.
- `(1, 2)`: 4 unigrams + 3 bigrams = 7 features.

## The lesson

A document of `L` tokens has about `L` unigrams but also about `L` bigrams and `L` trigrams, and most bigrams occur once: the vocabulary explodes while each feature becomes rarer. The bigram `not good` is a feature of its own, separate from `good`, so a linear model can give it a negative weight
(chapter section 6.6). Character n-grams make misspellings still share most of their pieces (`passwrod` and `password`).
