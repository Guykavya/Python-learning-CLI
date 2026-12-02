- **No `try`/`except`**: `PackageNotFoundError` stops the whole training run because of one missing package.
- **A bare `except:`** hides every other error. Catch `importlib.metadata.PackageNotFoundError` only.
- **`import numpy; numpy.__version__`** for each name: needs the package imported by name, fails for `scikit-learn` (the module is
  `sklearn`), and imports heavy libraries just to read a number.
- **A list of pairs or a set** instead of a dict: the order is lost and the JSON shape differs from `run.json`.
- **`platform.platform()`** instead of `platform.system()`: a much longer string that differs on every machine.
