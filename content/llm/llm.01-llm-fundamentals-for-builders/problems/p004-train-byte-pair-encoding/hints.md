## Hint 1

Do it on `"low lower lowest"` by hand: write each word as characters plus `_`, count adjacent pairs (a word that occurs twice counts twice), pick the maximum, merge it inside every word, and repeat. Where does the rule for ties come in?

## Hint 2

```text
words = Counter(w + "_" for w in text.split());  vocab = {w: list(w)}
repeat n_merges times: count pairs weighted by words[w]; stop if none; best = max(pairs, key=(count, pair)); merge best in every word
encode: for each word: symbols = list(word + "_"); for pair in merges (in order): symbols = merge_pair(symbols, pair)
```
