## Walk-through

1. All-zero logits: `m = 0`, `Σ e^0 = C`, `lse = ln C`, loss `= ln C − 0`. Both columns print the same number: `0.693`, `2.303`, `4.605`.
2. `wrong = [0, 0, 0, 5, 0, …]`, true class 0: `m = 5`, sum `= 1 + 9 e^(−5) = 1.060641`, `lse = 5 + 0.058875 = 5.058875`. The loss is
   `lse − logits[0] = 5.058875 − 0 = 5.059`.
3. `right = [5, 0, 0, …]`, true class 0: the same `lse = 5.058875`, minus `logits[0] = 5`: `0.059`.

## The lesson

`ln C` is the loss of a model that knows nothing and says so: probabilities spread evenly. It is the number to expect at step 0
(0.69 for 2 classes, 2.30 for 10). A model that is confident and wrong pays roughly the margin of its wrong logit (5.06 here), so a
first loss far above `ln C` means the initial logits are large: a bad initialisation scale or a bug. Being confident and right costs
almost nothing (0.06). Cross-entropy punishes confident mistakes hard, which is exactly what drives learning.
