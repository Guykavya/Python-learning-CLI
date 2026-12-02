# Train BPE

Chapter section 1.4. Write the chapter's byte-pair encoder in `solution.py`.

1. Keep the chapter's pre-tokeniser (it is in the starter): `pretok = re.compile(r" ?[A-Za-z]+| ?\d+| ?[^\sA-Za-z\d]+|\s+")`. A leading
   space belongs to the word that follows it.
2. `train_bpe(text, n_merges)` returns the list of learned merges, each a pair of strings `(a, b)`:
   - count the words of `text` (`pretok.findall`); every word starts as a tuple of its characters;
   - repeat up to `n_merges` times: count every adjacent pair of symbols **weighted by the word's frequency**; if there are no pairs
     left, stop early; otherwise pick `best = max(pairs, key=lambda p: (pairs[p], p))` (highest count; **ties: the larger pair** in
     tuple order), record it, and replace every occurrence of `a, b` in every word by the single symbol `a + b` (left to right, without
     overlaps).
3. `class BPETokenizer(base_chars, merges)`:
   - `itos` = the base characters (in the given order) followed by `a + b` for each merge, in merge order; `stoi` the inverse; `len()`;
   - `encode(s)`: for each word of `pretok.findall(s)`, start from its characters and repeatedly merge the adjacent pair whose merge was
     **learned earliest** (the smallest index in `merges`); if two positions hold that same pair, the leftmost first; stop when no
     adjacent pair is a learned merge. Return the ids of all words, concatenated;
   - `decode(ids)`: join the symbols (nothing is lost, so `decode(encode(s)) == s` for any text made of the base characters).

Standard library only.

## Example

```python
train_bpe("low low low lower newest newest widest", 6)
# [('o', 'w'), ('l', 'ow'), ('s', 't'), ('e', 'st'), (' ', 'low'), ('w', 'est')]
train_bpe("a b", 5)          # [(' ', 'b')]  (after one merge no pair is left)

tok = BPETokenizer(["a", "b", "c"], [("b", "c"), ("a", "b")])
tok.itos                     # ['a', 'b', 'c', 'bc', 'ab']
tok.encode("abc")            # [0, 3]   -> 'a' + 'bc': the merge (b, c) was learned first
tok.decode([0, 3])           # 'abc'
```
