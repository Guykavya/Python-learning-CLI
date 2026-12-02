- **Fixing only one of the two lines.** Both biases used `.mean`. Symptom: the other bias still fails with a factor of `N`.
- **Removing the `/ len(y)` from `dlogits` instead.** Then the biases are right but `W1` and `W2` become `N` times too large.
  Symptom: "W1: relative error ... leave them as they were".
- **Testing with a batch of 1.** Sum and mean are the same there, so the bug hides. Always gradient-check with `N > 1`.
- **Trusting a falling loss.** A gradient that is wrong only in size still points downhill; the loss falls, just more slowly.
