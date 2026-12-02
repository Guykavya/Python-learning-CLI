## Approach

`importlib.metadata.version(name)` reads the version of an installed distribution from its metadata and raises
`PackageNotFoundError` when there is none. We catch exactly that exception inside the loop, so one missing package gives `None` for
that key and the others are still recorded. A dict keeps the insertion order, so the order of the request is kept.

## Code

```python
import importlib.metadata
import platform


def env_record(packages):
    versions = {}
    for name in packages:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return {"python": platform.python_version(), "system": platform.system(), "packages": versions}
```

## Complexity

`O(k)` metadata lookups for `k` packages.

## Another way

`pip freeze` lists every installed package; it is the right tool for a lockfile. A small `env_record` for the few libraries that
matter (scikit-learn, NumPy, pandas) is easier to compare run by run. Note that `sklearn.__version__` also works, but only for
packages that you have imported and that expose `__version__`; the metadata call works for any installed distribution without
importing it.
