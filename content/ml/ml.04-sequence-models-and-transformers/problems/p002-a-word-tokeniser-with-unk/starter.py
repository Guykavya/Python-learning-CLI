import collections
import re

word_re = re.compile(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]")


class WordTokenizer:
    PAD, UNK = "<pad>", "<unk>"

    def __init__(self, text, min_freq=1):
        self.itos = [self.PAD, self.UNK]                # TODO: add the kept tokens, most frequent first
        self.stoi = {w: i for i, w in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        return []                                       # TODO

    def decode(self, ids):
        return ""                                       # TODO

    def unk_rate(self, s):
        return -1.0                                     # TODO
