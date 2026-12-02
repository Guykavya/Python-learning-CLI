class CharTokenizer:
    PAD, UNK = "<pad>", "<unk>"

    def __init__(self, text):
        self.itos = []                                  # TODO: ["<pad>", "<unk>"] + the sorted distinct characters
        self.stoi = {}                                  # TODO: symbol -> id

    def __len__(self):
        return len(self.itos)

    def encode(self, s, strict=False):
        return []                                       # TODO: ids; unknown -> 1, or KeyError when strict

    def decode(self, ids):
        return ""                                       # TODO: join the symbols, skipping ids 0 and 1
