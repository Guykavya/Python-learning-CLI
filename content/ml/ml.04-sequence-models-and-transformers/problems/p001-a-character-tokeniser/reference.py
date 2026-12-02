class CharTokenizer:
    PAD, UNK = "<pad>", "<unk>"

    def __init__(self, text):
        chars = sorted(set(text))
        self.itos = [self.PAD, self.UNK] + chars                 # id 0 = padding, id 1 = unknown
        self.stoi = {c: i for i, c in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s, strict=False):
        if strict:
            for c in s:
                if c not in self.stoi:
                    raise KeyError(f"character {c!r} is not in the vocabulary")
        return [self.stoi.get(c, 1) for c in s]

    def decode(self, ids):
        return "".join(self.itos[i] for i in ids if i > 1)
