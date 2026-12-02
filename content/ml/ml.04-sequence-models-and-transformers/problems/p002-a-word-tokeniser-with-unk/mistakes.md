- **`text.split()`** instead of the regular expression: `"mat."` becomes one token, so `"."` is never a token and the vocabulary is wrong.
- **Keeping words with `count > min_freq`** instead of `>=`: with `min_freq=2` the words seen exactly twice disappear.
- **Sorting only by count**: equal counts come out in first-seen order, so the ids depend on the text order. Break ties alphabetically.
- **`unk_rate` on characters or on unique words**: it is a fraction of the token *occurrences* in `s`; `"the dog sat."` has 4 tokens,
  2 unknown, so 0.5.
- **Dividing by zero** on an empty string: return `0.0`.
