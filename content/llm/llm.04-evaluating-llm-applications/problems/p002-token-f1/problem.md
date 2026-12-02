# Token F1

Chapter section 4.1. **Token F1** measures how many words an answer shares with a reference: the F1 (harmonic mean) of **precision** (share of the answer's words that are in the reference) and **recall** (share of the reference's words that are in the answer), counted over **word occurrences** (a multiset), not distinct words. `words(text)` from problem p001 is given.

Write `token_f1(pred, gold)`:

- `p = Counter(words(pred))`, `g = Counter(words(gold))`; `common = sum((p & g).values())` (for each word, the **smaller** of its two counts);
- **both** answers empty → `1.0`; exactly one empty, or `common == 0` → `0.0`;
- `precision = common / (number of words in pred)`, `recall = common / (number of words in gold)`; return `2·precision·recall / (precision + recall)`.

## Example

```text
token_f1("it weighs 2.9 kg", "weighs 2.9 kg")   precision 3/4, recall 3/3  ->  2·0.75·1 / 1.75 = 0.8571
```
