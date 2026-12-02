import collections
import re

word_re = re.compile(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]")


class WordTokenizer:
    PAD, UNK = "<pad>", "<unk>"

    def __init__(self, text, min_freq=1):
        counts = collections.Counter(word_re.findall(text))
        kept = sorted((w for w, c in counts.items() if c >= min_freq), key=lambda w: (-counts[w], w))
        self.itos = [self.PAD, self.UNK] + kept
        self.stoi = {w: i for i, w in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        return [self.stoi.get(w, 1) for w in word_re.findall(s)]

    def decode(self, ids):
        return " ".join(self.itos[i] for i in ids)

    def unk_rate(self, s):
        ids = self.encode(s)
        return sum(i == 1 for i in ids) / len(ids) if ids else 0.0
