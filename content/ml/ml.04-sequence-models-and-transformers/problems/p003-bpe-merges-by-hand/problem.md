# BPE merges by hand

Chapter section 1.4. Byte-pair encoding starts from characters and repeatedly **merges the most frequent adjacent pair** of symbols,
counted over a word-frequency table. Encoding new text applies the learned merges **in the order they were learned**.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

The code is the chapter's `train_bpe` with one added `print`, and the chapter's `BPETokenizer._word` renamed `pieces` so that it
returns the symbols instead of their ids.

**The chapter's tie rule.** `best = max(pairs, key=lambda p: (pairs[p], p))`: the highest count wins; if several pairs have the same
count, the **largest pair in tuple order** wins, that is the one whose first symbol is largest as a string, then the second symbol. In
string order a space `" "` is smaller than any letter, and `"e" < "h" < "u"`.

**The pre-tokeniser.** `pretok` cuts text into words and attaches the **leading space** to the word that follows it, so `" hug"` (with
a space) and `"hug"` (the first word, no space) are different words. Pairs never cross word boundaries.

```python
import collections
import re

pretok = re.compile(r" ?[A-Za-z]+| ?\d+| ?[^\sA-Za-z\d]+|\s+")


def train_bpe(text, n_merges):
    word_freq = collections.Counter(pretok.findall(text))
    vocab = {w: tuple(w) for w in word_freq}
    merges = []
    for _ in range(n_merges):
        pairs = collections.Counter()
        for w, syms in vocab.items():
            f = word_freq[w]
            for a, b in zip(syms, syms[1:]):
                pairs[(a, b)] += f
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))           # ties broken deterministically
        print(f"merge {len(merges) + 1}: {best} seen {pairs[best]} times")   # added for this exercise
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

    def pieces(self, w):                                         # the chapter's _word, returning symbols instead of ids
        syms = list(w)
        while len(syms) > 1:
            pairs = [(self.rank.get((a, b), 1e9), i) for i, (a, b) in enumerate(zip(syms, syms[1:]))]
            r, i = min(pairs)
            if r == 1e9:
                break
            syms[i:i + 2] = [syms[i] + syms[i + 1]]
        return syms


text = "hug hug pug pun bun hugs"
print("words:", pretok.findall(text))
merges = train_bpe(text, 3)
bpe = BPETokenizer(sorted(set(text)), merges)
print("vocabulary size:", len(bpe.itos))
for w in (" hugs", " bun", "puns"):
    print(repr(w), "->", bpe.pieces(w))
```

Lists print with quotes around each string, for example `[' ', 'b']`; a tuple of two strings prints as `('u', 'g')`.

## Example

For the text `"ab ab"` the words are `['ab', ' ab']`. Pair counts: `('a', 'b')` 2, `(' ', 'a')` 1, so the first merge line would read
`merge 1: ('a', 'b') seen 2 times`.

## After you answer

Change the third word to `"hug"` (so the text is `"hug hug hug pun bun hugs"`). Which merge changes, and why?
