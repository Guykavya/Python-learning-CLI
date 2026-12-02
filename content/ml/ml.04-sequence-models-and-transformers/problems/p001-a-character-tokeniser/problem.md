# A character tokeniser

Chapter section 1.2. A network takes numbers, so text is cut into **tokens** and each token is given an id from a fixed list, the
**vocabulary**. The simplest token is one character.

Write `class CharTokenizer` in `solution.py`, in the chapter's layout:

- `CharTokenizer(text)` builds `self.itos` (id → symbol): first the two special symbols `"<pad>"` (id 0) and `"<unk>"` (id 1), then
  every **distinct** character of `text`, **sorted** (Python's normal string order, so `"\n"` and `" "` come before letters).
  `self.stoi` is the reverse dictionary (symbol → id).
- `len(tok)` is the vocabulary size.
- `tok.encode(s)` returns the list of ids. A character that is not in the vocabulary becomes `1` (`<unk>`).
- `tok.encode(s, strict=True)` instead raises `KeyError` for the first unknown character, and the message contains that character
  (for example `character 'é' is not in the vocabulary`).
- `tok.decode(ids)` joins the symbols and **drops** ids 0 and 1, so padding and unknowns vanish from the text.

Standard library only (no torch needed).

## Example

```python
tok = CharTokenizer("hello world")
tok.itos            # ['<pad>', '<unk>', ' ', 'd', 'e', 'h', 'l', 'o', 'r', 'w']
len(tok)            # 10
tok.encode("hold")  # [5, 7, 6, 3]
tok.decode(tok.encode("hold"))  # 'hold'
tok.encode("hi!")   # [5, 1, 1]   ('i' and '!' were never seen)
tok.decode([5, 1, 0, 7])        # 'ho'
tok.encode("hi", strict=True)   # KeyError: "character 'i' is not in the vocabulary"
```
