## Hint 1

Which function of `importlib.metadata` returns the version string of an installed distribution? What does it do when the package is
not installed?

## Hint 2

The missing-package case is an exception. Which `try` / `except` turns it into `None` for that one package only?

## Hint 3

```text
versions = {}
for name in packages:
    try: versions[name] = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError: versions[name] = None
return {"python": ..., "system": ..., "packages": versions}
```
