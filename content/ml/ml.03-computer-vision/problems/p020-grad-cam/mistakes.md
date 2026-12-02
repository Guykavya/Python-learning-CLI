- **Averaging over the channel dimension** (`grad.mean(1)`) instead of over positions: you get a `(h, w)` "weight" and a different method.
- **Gradient with respect to the input `x`**: that is a saliency map at full resolution, not Grad-CAM; the shape test (`(h, w)` of the
  feature maps) fails.
- **No ReLU**: negative evidence stays in the map and the peak can sit on the bar instead of the square.
- **Dividing by the maximum when it is 0**: `nan` everywhere. Return the zero map unchanged.
- **Leaving the model in train mode**: dropout in the head makes every call different.
- **`logits.backward()` on all scores, or on `logits.sum()`**: the map then explains the sum of the classes, not class `c`.
