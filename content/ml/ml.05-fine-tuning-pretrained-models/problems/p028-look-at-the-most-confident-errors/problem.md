# Look at the most confident errors

Chapter section 7.4. A single accuracy number hides *where* a model fails. The first habit: read the mistakes the model was **most
sure** about. They are sarcasm, mixed reviews, or label noise, and each kind calls for a different fix.

Write `top_errors(texts, probs, y, k)`:

- `probs` is an array `(n, n_classes)` of probabilities, `y` the true labels; the prediction is `probs.argmax(1)` and the confidence
  `probs.max(1)`;
- return at most `k` **wrong** predictions as dictionaries `{"index", "text", "label", "pred", "confidence"}` (`index`, `label`,
  `pred` as `int`, `confidence` as `float`), sorted by confidence from high to low; **ties by index**, smaller first;
- fewer than `k` errors: return them all; no error: an empty list.

## Example

```python
texts = ["great", "awful", "fine", "meh"]
probs = np.array([[0.1, 0.9], [0.2, 0.8], [0.6, 0.4], [0.2, 0.8]])
top_errors(texts, probs, [1, 0, 1, 0], k=2)
# [{'index': 1, 'text': 'awful', 'label': 0, 'pred': 1, 'confidence': 0.8},
#  {'index': 3, 'text': 'meh', 'label': 0, 'pred': 1, 'confidence': 0.8}]
```
