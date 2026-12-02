## Approach

BPE grows a vocabulary from the data: the merges are the vocabulary, in the order learned. Encoding replays the same merges on new text, so the order matters. The result depends on the training text: words that were frequent become one token, words far from the corpus split into many small pieces.

## Code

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
```

## Cost

Training: `n_merges` passes over the distinct words. Encoding: `len(merges)` passes per word.

## Another way

The chapter's measurements: after 60 merges the sentence `the tokenizer reads tokens` is 4 tokens, but `quantum chromodynamics` (21 letters) is still 21 tokens. Real tokenizers work on bytes (so any text can be encoded) and train on huge mixed corpora; the idea is the same. Tie rules matter: another rule (for example the first pair found) gives different, equally valid, merges, so the problem fixes one.
