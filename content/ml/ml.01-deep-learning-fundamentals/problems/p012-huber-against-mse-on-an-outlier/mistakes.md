- **Leaving out `− ½ δ`** in the linear piece: the loss jumps at `|e| = δ` (the chapter's example gives 1.614 instead of 1.514).
- **Gradient `δ·sign(e)` everywhere**: correct only for large errors; small errors then all get the same push regardless of size.
- **Missing `/ N`**: the gradient is N times too large (the test names the factor).
- **Comparing `e` instead of `|e|` with δ** (`e <= delta`): every large negative error falls into the quadratic piece, and the outlier
  protection only works on one side.
