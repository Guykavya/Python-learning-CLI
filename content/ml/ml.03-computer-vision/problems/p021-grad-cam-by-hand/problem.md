# Grad-CAM by hand

Chapter section 7.2. Grad-CAM turns the last feature maps `A` (shape `K x h x w`) and the gradient `G` of a class score with respect
to them into a heat map in three steps: (1) one weight per channel, the **mean** of that channel's gradient; (2) the weighted sum of the
maps; (3) a ReLU, so that only regions that push the class score **up** remain. For display it is then divided by its maximum.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch

A = torch.tensor([[[1., 2.], [0., 6.]],
                  [[4., 0.], [2., 8.]]])            # two 2x2 feature maps
G = torch.tensor([[[1.0, 0.5], [0.5, 0.0]],
                  [[-0.5, 0.0], [0.25, -0.25]]])    # d(score) / dA for each map

w = G.mean(dim=(1, 2))
print(w.tolist())
s = (w[:, None, None] * A).sum(0)
print(s.tolist())
cam = torch.relu(s)
print(cam.tolist())
print((cam / cam.max()).tolist())
print(divmod(int(cam.argmax()), 2))
```

`argmax` on a 2-D tensor returns the index into the flattened tensor (row by row); `divmod(i, width)` turns it back into
`(row, column)`. All the numbers here are exact in binary, so `.tolist()` prints them without rounding noise.

## Example

With one map `[[1, 3], [2, 0]]` and gradient `[[2, 2], [2, 2]]` the weight is `2.0`, the weighted sum `[[2.0, 6.0], [4.0, 0.0]]`, the
normalised map `[[0.333..., 1.0], [0.666..., 0.0]]` and the peak `(0, 1)`.

## After you answer

What would the heat map be without the ReLU, and why does the chapter keep only the positive part? Map 1 has a large value at the
bottom right (8.0) and still lowers the score: what does a negative channel weight mean?
