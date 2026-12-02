# An environment fingerprint

Chapter sections 1.1 and 2.1. A pickled model can fail to load, or quietly give other numbers, under another library version. So every
run record stores the **environment**. Write `env_record(packages)`:

- `packages` is a list of distribution names, for example `["numpy", "scikit-learn"]`;
- return a dictionary with exactly three keys:
  - `"python"`: `platform.python_version()` (for example `"3.14.4"`),
  - `"system"`: `platform.system()` (for example `"Linux"`),
  - `"packages"`: a dictionary from each name in `packages` to its installed version string, found with
    `importlib.metadata.version(name)`, **in the order given**;
- a package that is not installed gets the value `None`. It must **not** raise an exception, because a record that crashes the training
  run is worse than a record with a gap.

The result must be JSON-serialisable (it goes into `run.json`).

## Example

```python
>>> env_record(["numpy", "not-a-real-package"])
{'python': '3.14.4', 'system': 'Linux', 'packages': {'numpy': '2.5.4', 'not-a-real-package': None}}
```

(Your versions will differ: they are the ones installed on your machine.)
