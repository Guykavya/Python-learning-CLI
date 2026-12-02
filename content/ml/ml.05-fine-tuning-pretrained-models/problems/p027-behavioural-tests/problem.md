# Behavioural tests

Chapter section 7.5. A held-out accuracy says how often a model is right on average; **behavioural tests** check specific abilities
with small hand-written cases. Two kinds:

- **invariance**: a change that must **not** alter the answer ("the acting in *titanic* was superb" vs "... in *casablanca* ...");
- **directional**: a change that must move the score in a known direction (adding "but the ending is terrible" must lower
  P(positive)).

Write, in plain Python:

1. `invariance_failures(predict, pairs)`: `predict(list_of_texts)` returns a list of labels; `pairs` is a list of `(text, changed)`
   tuples. Return the list of indices `i` where the two labels differ.
2. `directional_failures(score, pairs, expected)`: `score(list_of_texts)` returns a list of P(positive); `expected[i]` is `"up"` or
   `"down"`. A pair fails unless the score of `changed` is **strictly** higher (`"up"`) or lower (`"down"`) than the score of
   `text`. Return the failing indices. Raise `ValueError` if `expected` has another value or a different length.

Models are expensive: call `predict` / `score` **at most twice** per function (once for all original texts and once for all changed
ones, or once for everything), always with a **list** of strings. The tests pass fake models with known failures.

## Example

```python
predict = lambda texts: [1 if "superb" in t or "titanic" in t else 0 for t in texts]
invariance_failures(predict, [("titanic was bad", "casablanca was bad"), ("x was superb", "y was superb")])   # [0]
```
