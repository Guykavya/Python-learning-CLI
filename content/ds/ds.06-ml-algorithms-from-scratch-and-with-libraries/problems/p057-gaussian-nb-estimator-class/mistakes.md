- Checking fittedness with `hasattr(self, "classes_")` but setting `classes_` in `__init__`: never "unfitted".
- A wrong-shaped `X` that broadcasts silently (`(n, 3)` against `(K, 4)` raises, but `(n, 1)` would broadcast!) instead of a clear error.
- Raising a plain `Exception`: callers cannot catch it specifically.
- Writing `return self.classes_[np.argmax(self._jll(X), axis=1)]`: Python reads `self.classes_` **before** calling `_jll`, so an unfitted model
  raises `AttributeError` instead of `NotFittedError`. Run the checks first.
