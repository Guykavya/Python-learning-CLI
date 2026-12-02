# Does it copy its training text?

Chapter section 8.4. A language model can memorise. A simple check: for start positions spread over a text, find the longest stretch
starting there that appears **verbatim** in the training text, and average. The yardstick is real unseen text: in the chapter,
validation text scored 36.0 characters and generated text 7.7, so the model was inventing, not reciting.

Write `mean_longest_match(s, train, step=10, cap=80)` in `solution.py`, the chapter's function with the training text passed in:

- start positions `i = 0, step, 2·step, …` while `i < len(s) - cap` (exactly `range(0, len(s) - cap, step)`);
- at each start, the length `n` of the longest prefix of `s[i:]` that occurs in `train`, **at most `cap`**; a match **shorter than 5**
  counts as 0 (short matches are everywhere and mean nothing);
- return the mean as a Python float, or `0.0` when there is no start position.

The chapter's loop grows `n` from 5 while `s[i:i+n+1] in train`; the test compares your result with a slow brute force that tries
every length, on short strings. Standard library and NumPy only.

## Example

```python
train = "the cat sat on the mat"
mean_longest_match("the cat sat on a hat ... the dog", train, step=4, cap=10)
# starts 0, 4, 8, 12, 16, 20: matches 10, 10, 7, 0, 0, 0  -> 4.5
mean_longest_match("xyz" * 20, train, step=5, cap=10)        # 0.0: nothing matches
```
