## Approach

Training counts pairs on the word-frequency table (a text has far fewer distinct words than words), merges the winner everywhere, and
repeats. Encoding replays the merges in the order they were learned, which is exactly what makes encoding deterministic and consistent
with training: a word from the training text is cut the same way the trainer cut it.

## Code

```python

import collections
import re

pretok = re.compile(r" ?[A-Za-z]+| ?\d+| ?[^\sA-Za-z\d]+|\s+")


def train_bpe(text, n_merges):
    word_freq = collections.Counter(pretok.findall(text))
    vocab = {w: tuple(w) for w in word_freq}                         # word -> tuple of symbols
    merges = []
    for _ in range(n_merges):
        pairs = collections.Counter()
        for w, syms in vocab.items():
            f = word_freq[w]
            for a, b in zip(syms, syms[1:]):
                pairs[(a, b)] += f
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))               # ties: the larger pair wins
        merges.append(best)
        merged = best[0] + best[1]
        for w, syms in vocab.items():
            if best[0] not in syms:
                continue
            out, i = [], 0
            while i < len(syms):
                if i + 1 < len(syms) and (syms[i], syms[i + 1]) == best:
                    out.append(merged)
                    i += 2
                else:
                    out.append(syms[i])
                    i += 1
            vocab[w] = tuple(out)
    return merges


class BPETokenizer:
    def __init__(self, base_chars, merges):
        self.merges = merges
        self.rank = {m: i for i, m in enumerate(merges)}
        self.itos = list(base_chars) + [a + b for a, b in merges]
        self.stoi = {s: i for i, s in enumerate(self.itos)}
        self.cache = {}

    def __len__(self):
        return len(self.itos)

    def _word(self, w):
        if w in self.cache:
            return self.cache[w]
        syms = list(w)
        while len(syms) > 1:
            pairs = [(self.rank.get((a, b), 1e9), i) for i, (a, b) in enumerate(zip(syms, syms[1:]))]
            r, i = min(pairs)
            if r == 1e9:                                             # no learned merge applies any more
                break
            syms[i:i + 2] = [syms[i] + syms[i + 1]]
        self.cache[w] = [self.stoi[s] for s in syms]
        return self.cache[w]

    def encode(self, s):
        return [t for w in pretok.findall(s) for t in self._word(w)]

    def decode(self, ids):
        return "".join(self.itos[i] for i in ids)
```

## Complexity

Training: O(n_merges · S) where S is the total number of symbols over the distinct words (each round recounts all pairs). That is fine
for a few hundred merges on a few hundred kilobytes; real implementations update the pair counts incrementally. Encoding a word of
length m: O(m²) in the worst case (m merges, each scanning m pairs); the cache makes repeated words free.

## Another way

Production tokenisers (GPT-2 and later) run the same algorithm on **bytes** instead of characters, so the 256 base symbols cover every
possible text and no `<unk>` exists. They also keep a priority queue of pair counts instead of recounting, and some (SentencePiece's
unigram model) choose the vocabulary by likelihood instead of greedy merging.
