- **An averaged velocity** `v = μv + (1 − μ)g`: that is Adam's first moment, not SGD momentum. Step 1 of the example gives 0.98
  instead of 0.8 (the test names it).
- **Rebinding** `self.params[i] = p - step` or `p = p - step`: the network's arrays never change, training does nothing.
- **One shared velocity** for all parameters (or a scalar): shapes clash, or W and b push each other.
- **Creating the velocity inside `_update`**: it is reset to 0 every step, so momentum never builds up and the result equals plain SGD.
- **Storing the gradient itself as the velocity** (`self.v[i] = g` on the first step, then `self.v[i] *= mu; self.v[i] += g`):
  the in-place updates then change the caller's gradient array.
