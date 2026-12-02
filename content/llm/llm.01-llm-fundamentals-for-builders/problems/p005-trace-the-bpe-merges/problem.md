# Trace the BPE merges

Chapter section 2.2. The program below trains byte-pair encoding on a six-word corpus and encodes two short texts. Hand-trace it and write **every line it prints**, in order, in `answer.txt`. Use the chapter's rule: pair frequency = sum of the word frequencies, **ties go to the larger pair** (`max` of `(count, pair)`), and `_` marks the end of a word.

```python
from collections import Counter

END = "_"

def merge_pair(symbols, pair):
    out, i = [], 0
    while i < len(symbols):
        if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == pair:
            out.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return out

def train_bpe(text, n_merges):
    words = Counter(w + END for w in text.split())
    vocab = {w: list(w) for w in words}
    merges = []
    for _ in range(n_merges):
        pairs = Counter()
        for w, symbols in vocab.items():
            for a, b in zip(symbols, symbols[1:]):
                pairs[(a, b)] += words[w]
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))
        merges.append(best)
        vocab = {w: merge_pair(s, best) for w, s in vocab.items()}
    return merges

def bpe_encode(text, merges):
    tokens = []
    for w in text.split():
        symbols = list(w + END)
        for pair in merges:
            symbols = merge_pair(symbols, pair)
        tokens.extend(symbols)
    return tokens

merges = train_bpe("hug hug hug pug pug pun", 4)
for i, (a, b) in enumerate(merges, 1):
    print(i, a + "+" + b)
print(bpe_encode("hug pun", merges))
print(len(bpe_encode("hug pun", merges[:1])), "tokens after one merge")
```

## Example

For the corpus `"ab ab"` the symbols are `a b _`; the pairs are `(a,b)` with 2 and `(b,_)` with 2: a tie, and `("b", "_")` is the larger tuple, so the first merge is `b+_`.

## After you answer

The first merge was a tie. Which two pairs tied, and what would a learner using `Counter.most_common` have merged instead?
