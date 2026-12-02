import collections
import re

pretok = re.compile(r" ?[A-Za-z]+| ?\d+| ?[^\sA-Za-z\d]+|\s+")


def train_bpe(text, n_merges):
    """Return the list of learned merges, each a pair of strings (a, b)."""
    return []                                                        # TODO


class BPETokenizer:
    def __init__(self, base_chars, merges):
        self.merges = merges
        self.itos = list(base_chars) + [a + b for a, b in merges]
        self.stoi = {s: i for i, s in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        return [self.stoi[c] for c in s]                             # TODO: apply the merges, earliest-learned first

    def decode(self, ids):
        return "".join(self.itos[i] for i in ids)
