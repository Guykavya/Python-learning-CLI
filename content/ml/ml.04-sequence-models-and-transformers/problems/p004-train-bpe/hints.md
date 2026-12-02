## Hint 1

Keep two structures: `word_freq` (word → how often it occurs) and `vocab` (word → its current tuple of symbols). Why is counting pairs
over the *distinct* words, multiplied by their frequency, much faster than walking the whole text every time?

## Hint 2

Merging inside one word is a left-to-right scan: when `(syms[i], syms[i + 1]) == best`, append the glued symbol and jump by 2,
otherwise append `syms[i]` and move by 1. For encoding, give each merge a **rank** (its index); at each step, among all adjacent pairs,
take the one with the smallest rank. `min` over `(rank, position)` tuples does both the rank and the leftmost rule.

## Hint 3

```text
train_bpe: word_freq = Counter(pretok.findall(text)); vocab = {w: tuple(w)}
  repeat n_merges: pairs = Counter(); for each word: for each adjacent (a, b): pairs[(a, b)] += word_freq[w]
                   if no pairs: break; best = max(pairs, key=(count, pair)); merges.append(best); rewrite every word
encode word: syms = list(w); while len(syms) > 1:
  r, i = min((rank.get(pair, inf), i) for each adjacent pair); if r is inf: break; syms[i:i+2] = [syms[i] + syms[i+1]]
```
