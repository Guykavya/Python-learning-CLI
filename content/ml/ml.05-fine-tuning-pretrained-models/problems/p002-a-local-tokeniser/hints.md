## Hint 1

What does `{w: i for i, w in enumerate(["a", "b", "a"])}` give? Which id does `"a"` get, and which id is never used? How do you keep
only the first occurrence of each word and keep the order?

## Hint 2

Lower-case the word list before removing repeats: `"Film"` and `"film"` are the same word for an uncased tokeniser.

## Hint 3

```text
vocab = 5 special tokens
for w in words: w = w.lower(); if w not in vocab: append w
return BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)
```
