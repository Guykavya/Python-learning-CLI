## Approach

The vocabulary is a list (`itos`, id → symbol) and a dictionary (`stoi`, symbol → id) that are each other's inverse. Sorting makes the
ids reproducible: the same text always gives the same ids, whatever order the characters first appeared in. The two special symbols
take the first ids so that every vocabulary agrees on them.

## Code

```python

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
```

## Complexity

Building: O(n log n) for a text of n characters (the sort is over at most the distinct characters, so in practice O(n)). Encoding and
decoding: O(len(s)) dictionary or list lookups.

## Another way

The project in section 9 uses a **strict** vocabulary with no special symbols at all (`CharVocab`): there an unknown character in a
prompt is an error, because a silent `<unk>` would make the model answer a different question. Production tokenisers avoid the problem
by working on **bytes**: every text is a sequence of the 256 possible byte values, so nothing is ever unknown.
