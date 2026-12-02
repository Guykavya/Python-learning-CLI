# A word tokeniser with `<unk>`

Chapter section 1.3. Words make short sequences but a huge vocabulary, and new text always contains words the vocabulary has never seen
(**out of vocabulary**, OOV). Every one of them becomes `<unk>` and its meaning is lost. Rare words are usually dropped from the
vocabulary on purpose (`min_freq`), which trades a smaller table for more unknowns.

Write `class WordTokenizer` in `solution.py`:

- Split text with the chapter's regular expression (copy it): `word_re = re.compile(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]")`. A word is a
  run of letters or underscores, a number is a run of digits, and every other non-space character is a token on its own.
- `WordTokenizer(text, min_freq=1)`: count the tokens of `text`. Keep the ones that occur **at least `min_freq` times**. `self.itos` is
  `["<pad>", "<unk>"]` followed by the kept tokens ordered by **count, highest first; ties in alphabetical order**. `self.stoi` is
  the inverse dictionary. `len(tok)` is the size of `itos`.
- `encode(s)`: the list of ids of the tokens of `s`; a token not in the vocabulary gets id `1`.
- `decode(ids)`: the symbols joined with single spaces (word tokenisation loses the original spacing).
- `unk_rate(s)`: the fraction of the tokens of `s` that are unknown, as a float; `0.0` for text with no tokens.

Standard library only.

## Example

```python
tok = WordTokenizer("the cat sat on the mat. the cat ran.", min_freq=2)
tok.itos                       # ['<pad>', '<unk>', 'the', '.', 'cat']
tok.encode("the dog sat.")     # [2, 1, 1, 3]
tok.decode([2, 4, 1])          # 'the cat <unk>'
tok.unk_rate("the dog sat.")   # 0.5
WordTokenizer("the cat sat on the mat. the cat ran.").itos[:6]   # ['<pad>', '<unk>', 'the', '.', 'cat', 'mat']
```
