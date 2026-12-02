## Hint 1

Which characters belong in the vocabulary, and in what order? `set(text)` gives the distinct ones; what does `sorted` do with them?
Where do the two special symbols go, and why do they need fixed ids?

## Hint 2

`dict.get(key, default)` returns the default when the key is missing: that is the whole `<unk>` rule in one call. For `strict=True`,
look each character up and raise before returning anything.

## Hint 3

```text
__init__: itos = ["<pad>", "<unk>"] + sorted(set(text)); stoi = {symbol: index for index, symbol in enumerate(itos)}
encode:   if strict: for c in s: if c not in stoi: raise KeyError(message naming c)
          return [stoi.get(c, 1) for c in s]
decode:   "".join(itos[i] for i in ids if i > 1)
```
