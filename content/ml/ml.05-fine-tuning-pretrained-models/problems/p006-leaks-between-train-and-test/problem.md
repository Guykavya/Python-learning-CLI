# Leaks between train and test

Chapter sections 2.1 and 7.6. A test review that also appears in the training data is not a test of generalisation: the model may
simply remember it. Duplicates are often not byte-identical: different case, doubled spaces, a trailing space.

Write, in plain Python:

1. `_norm(text)`: lower-case and collapse every run of whitespace (spaces, tabs, new lines) to one space, without leading or trailing
   spaces.
2. `count_overlap(train_texts, other_texts)`: how many texts **in `other_texts`** also occur in the training texts after `_norm`.
   Every occurrence in `other_texts` counts (a leaked text that appears twice in the test set counts twice: two test answers are
   inflated).
3. `leaked_texts(train_texts, other_texts)`: the **distinct** normalised texts that occur in both, sorted. An exact duplicate is
   listed once.

Use a set for the training texts, so each lookup is `O(1)`.

## Example

```python
count_overlap(["Hello  World", "x"], ["hello world", "y", "HELLO world "])      # 2
leaked_texts(["Hello  World", "x"], ["hello world", "y", "HELLO world "])       # ['hello world']
```
