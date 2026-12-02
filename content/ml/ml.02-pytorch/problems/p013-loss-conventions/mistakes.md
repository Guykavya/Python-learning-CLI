- **Squeezing silently.** `target.view_as(logits)` makes the test pass for `(5,)` vs `(5, 1)` but hides the upstream bug; the problem
  asks for a `ValueError`.
- **Softmax or sigmoid before the loss.** Both losses work on raw logits and apply the (stable) softmax/sigmoid themselves.
- **`BCELoss` instead of `BCEWithLogitsLoss`.** `BCELoss` expects probabilities; with logits it gives wrong values or errors.
- **Int targets for BCE.** `binary_cross_entropy_with_logits` needs a float target of the same dtype as the logits.
- **Calling `.item()` on the result.** The training loop needs a tensor with a graph to call `backward()` on.
