# Test-time augmentation

Chapter section 6.5. At prediction time, classify a few label-preserving variants of each input and **average the predicted
probabilities**. The average smooths out errors that depend on one exact view of the image.

Write `predict_proba(model, X, tta=False)` in `solution.py`:

- Put the model in eval mode and compute without gradients (`torch.no_grad()`).
- Views: `[X]`; with `tta=True`, also the horizontally flipped batch `X.flip(3)`. (The chapter's version used four one-pixel shifts
  instead, which suit digits; a flip suits photos of objects.)
- Return the **mean of the softmax probabilities** over the views, shape `(N, n_classes)`; every row sums to 1.
  Average probabilities, **not** logits.
- Do not change `X`.

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
model = nn.Sequential(nn.Flatten(), nn.Linear(4, 3))           # sees the pixel positions, so a flip changes its output
X = torch.tensor([[[[1.0, 0.0], [0.0, 0.0]]]])
p = predict_proba(model, X)                                       # (1, 3), sums to 1
q = predict_proba(model, X, tta=True)                             # the mean of p and of the flipped image's probabilities
pooled = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(1, 3))
torch.equal(predict_proba(pooled, X), predict_proba(pooled, X, tta=True))   # True: averaging pixels ignores a flip
```
