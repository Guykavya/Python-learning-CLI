# Train byte-pair encoding

Chapter section 2.2. Byte-pair encoding (BPE) starts with single characters and repeatedly **merges the most frequent adjacent pair** into a new symbol. After enough merges, frequent words become single tokens.

Write two functions, following the chapter exactly:

1. `train_bpe(text, n_merges)` returns the **ordered list of merged pairs** (each a tuple of two strings).
   - Split `text` on whitespace (`text.split()`); add the end-of-word marker `END = "_"` to every word, so `"low"` becomes the symbols `l o w _`.
   - The frequency of a word is how often it occurs in the text; the frequency of a pair is the sum, over the **distinct words**, of (word frequency × number of times the pair occurs in that word's current symbol list).
   - Each step picks the pair with the highest frequency; **ties are broken by taking the larger pair as a Python tuple comparison** (`max(pairs, key=lambda p: (pairs[p], p))`, so the alphabetically **largest** pair wins), merges it in every word and records it.
   - Stop early when there are no pairs left (every word is a single symbol): the list is then shorter than `n_merges`.
2. `bpe_encode(text, merges)` splits `text` into words, writes each word as characters plus `END`, applies the merges **in the order they were learned**, and returns the flat list of tokens of all words.

## Example

```text
train_bpe("low lower lowest", 4) = [("o", "w"), ("l", "ow"), ("low", "e"), ("t", "_")]
```
(step 1 is a tie between `l+o` and `o+w` with frequency 3: the larger tuple `("o","w")` wins.)

`bpe_encode("low lowest", merges)` with those four merges gives `["low", "_", "lowe", "s", "t_"]`.
