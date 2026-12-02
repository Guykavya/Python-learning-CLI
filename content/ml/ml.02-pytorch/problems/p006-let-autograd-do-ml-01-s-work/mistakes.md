- **Calling `requires_grad_()` on the caller's tensors.** It works once, but leaves them in the graph business: their `.grad` fills up
  and a second call returns the sum of two gradients.
- **`softmax` before `F.cross_entropy`.** The loss applies log-softmax itself; an extra softmax gives a different (wrong) loss and
  gradient without any error (section 3.4).
- **Summing instead of averaging.** `F.cross_entropy(..., reduction="sum")` makes every gradient N times too large.
- **Returning the loss tensor.** The problem asks for a float; `loss.item()` gives it.
- **Using `X.requires_grad_()`.** The inputs are data; only the parameters need gradients here.
