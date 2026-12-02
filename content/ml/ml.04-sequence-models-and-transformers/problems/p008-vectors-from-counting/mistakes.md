- **Crossing sentence boundaries** (joining all sentences into one list): `milk` and `my` become neighbours and the counts change.
- **Counting the word with itself** (`j == i`): the diagonal fills up with every occurrence and `cat` looks most like itself's frequency.
- **Not handling zero counts**: `log(0) = -inf`, and `max(-inf, 0)` is fine but `0/0 = nan` in an all-zero row is not; replace
  non-finite values by 0.
- **Dot product instead of cosine**: frequent words have long rows and become everyone's nearest neighbour.
- **Including the word itself** in `nearest`: its similarity with itself is 1, so it would always come first.
