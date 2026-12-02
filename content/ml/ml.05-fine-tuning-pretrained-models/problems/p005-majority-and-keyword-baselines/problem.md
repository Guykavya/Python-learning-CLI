# Majority and keyword baselines

Chapter section 2.2. Before training anything, compute what a model that knows nothing achieves. A fine-tuned transformer at 0.52 on a
set that is 52% positive has learned nothing; a keyword list that already scores 0.75 tells you what "good" must beat.

Write three functions (plain Python; no libraries needed):

1. `accuracy(pred, y)`: the share of positions where `pred[i] == y[i]`. Raise `ValueError` if the lengths differ or are 0.
2. `majority_baseline(y_train, y_test)`: predict, for every test example, the most common label **of the training labels**, and
   return the accuracy on `y_test`. On a tie, use the smallest label.
3. `keyword_baseline(texts, pos_words, neg_words)`: return a list of predictions, one per text. Lower-case the text, split on
   whitespace, strip the characters `.,!?` from both ends of each word, then count words in `pos_words` and in `neg_words`
   (every occurrence counts). Predict 1 if there are more positive words, 0 if there are more negative words, and **1 on a tie**
   (including no keyword at all).

## Example

```python
majority_baseline([1, 1, 0], [0, 1, 1, 1])                           # 0.75  (training majority is 1)
keyword_baseline(["Great fun!", "dull, dull, but great", "no idea"], {"great", "fun"}, {"dull"})   # [1, 0, 1]
```
