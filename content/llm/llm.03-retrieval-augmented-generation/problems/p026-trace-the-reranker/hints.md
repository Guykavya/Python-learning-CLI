## Hint 1

Tokenize the question first: `how`, `does` and `a` are stop words, so the terms are `long`, `refund`, `take`, and the bigrams are `(long, refund)` and `(refund, take)`. Then tokenize each passage and title the same way. Careful: `takes` ends in `es` and 3 letters remain, so it becomes `tak`, not `take`.

## Hint 2

c1: `refund`, `take` found (2/3); bigram `(refund, take)` found (1/2); the title has `refund` (1/3). c3 has `refund` and `long` but `takes` → `tak`; none of its adjacent pairs match. c4 has all three terms, both bigrams (`long refund`, `refund take`), and `refund` in the title.
