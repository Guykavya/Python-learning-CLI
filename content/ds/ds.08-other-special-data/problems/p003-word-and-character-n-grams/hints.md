## Hint 1

The words are `not`, `good`, `at`, `all` (all of length 2 or more, so the default tokeniser keeps all four). Bigrams are the three pairs of neighbours; list them alphabetically.

## Hint 2

`" cat "` has the 3-grams `" ca"`, `"cat"`, `"at "`. Sorting: a space comes before any letter, then `at ` (starts with `a`) comes before `cat` (starts with `c`). Unigrams (4) plus bigrams (3) = 7.
