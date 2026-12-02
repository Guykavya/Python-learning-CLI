- **Not weighting by word frequency**: counting each distinct word once gives different merges for `"low low low lower ..."`.
- **Breaking ties by first appearance** (`Counter.most_common(1)`): the merge list differs from the chapter's at the first tie, so the
  test on the `low ... widest` text fails at merge 1 (`('l', 'o')` instead of `('o', 'w')`).
- **Overlapping merges**: in `a a a` with best `(a, a)`, the result is `(aa, a)`, not `(aa, aa)`: jump by 2 after a merge.
- **Encoding by applying all merges in order to the whole text at once** (correct but slow), or by **frequency** in the new text
  (wrong): `encode("abc")` with merges `[(b, c), (a, b)]` must give `a + bc`.
- **No early stop**: when every word is a single symbol, `max` of an empty counter raises `ValueError`.
